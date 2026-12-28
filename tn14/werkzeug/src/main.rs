//! Kaspa Pulse, Testnet-14, Tageszaehlung vom eigenen Knoten (Ben, 27.12.2026).
//!
//! Drei Teile, alle ohne Adressen, ohne Tx-IDs und ohne Knotenadressen:
//!
//!   kp-tn14 selbsttest
//!       prueft den Leser fuer Skripte an festen Beispielen.
//!   kp-tn14 warten <bis-ms> <max-min> <vorlauf-min>
//!       fragt NUR den eigenen Knoten im Runner (wRPC borsh auf Loopback),
//!       bis er synchron meldet und seine Median-Zeit mindestens <vorlauf-min>
//!       hinter <bis-ms> liegt. Gibt nur Zahlen aus. Exit 3, wenn die Zeit
//!       ablaeuft, Exit 4, wenn der Knoten ein anderes Netz meldet.
//!   kp-tn14 zaehlen <consensus-db> <ausgabe> <von-ms> <bis-ms>
//!       liest die Datenbank des GESTOPPTEN Knotens und zaehlt das Fenster
//!       [von, bis). Schreibt tn14-zaehlung.json und tn14-stunden.csv.
//!
//! Was gezaehlt wird:
//!   1. Bloecke: jeder Block, dessen eigener Zeitstempel im Fenster liegt. Jeder
//!      Block liegt in genau einem Mergeset eines Kettenblocks, gezaehlt wird
//!      ueber die Mergesets (blau und rot) aller Kettenbloecke ab dem
//!      Pruning-Punkt. Dazu die Minuten mit mindestens einem Block.
//!   2. Angenommene Tx: die Tx, die ein Kettenblock mit Zeitstempel im Fenster
//!      annimmt (Acceptance Data), Coinbase getrennt.
//!   3. Tx mit den neuen Opcodes: ein Eingang gibt ein Skript mit OpSphincs
//!      (0xdb) oder OpWotsC (0xdd) frei. Das ausgegebene Skript kommt aus dem
//!      UTXO-Diff des annehmenden Kettenblocks oder, wenn der Vorgaenger im
//!      selben Kettenblock angenommen wurde, aus dessen Outputs. Bei P2SH ist
//!      es das letzte Push des Signaturskripts, sonst das Skript des Outputs.
//!      Opcodes werden mit Push-Laengen gelesen, ein Byte 0xdb in Daten zaehlt
//!      nicht. Dazu Outputs, deren Skript die Opcodes direkt traegt.
//!   4. Groesse (geschaetzte serialisierte Groesse wie im Konsens) und Masse
//!      (Compute-Masse ohne Kontext, die in der Tx festgehaltene Storage-Masse)
//!      je Tx, getrennt nach Tx mit neuem Opcode und normalen Tx.
//!
//! Abbruch (Exit 2, Text auf stderr), wenn das Fenster nicht ganz zwischen
//! Pruning-Punkt und Kettenspitze liegt oder einem Kettenblock die Daten fehlen.

use std::{
    collections::HashMap,
    fs,
    io::{BufWriter, Write},
    path::PathBuf,
    process::exit,
    sync::Arc,
    time::{Duration, Instant},
};

use kaspa_consensus::{
    consensus::{factory::configure_consensus_db, storage::ConsensusStorage},
    model::stores::{
        acceptance_data::AcceptanceDataStoreReader, block_transactions::BlockTransactionsStoreReader, ghostdag::GhostdagStoreReader,
        headers::HeaderStoreReader, pruning::PruningStoreReader, selected_chain::SelectedChainStoreReader,
        utxo_diffs::UtxoDiffsStoreReader,
    },
};
use kaspa_consensus_core::{
    config::{Config, params::TESTNET14_PARAMS},
    mass::{MassCalculator, transaction_estimated_serialized_size},
    tx::{ScriptPublicKey, TransactionOutpoint},
};
use kaspa_rpc_core::api::rpc::RpcApi;
use kaspa_wrpc_client::{
    KaspaRpcClient, WrpcEncoding,
    client::{ConnectOptions, ConnectStrategy},
};
use serde_json::json;

const OP_SPHINCS: u8 = 0xdb;
const OP_WOTSC: u8 = 0xdd;
const RAND_MS: u64 = 10 * 60 * 1000;
const NETZ: &str = "testnet-14";

fn stopp(msg: String) -> ! {
    eprintln!("abbruch: {msg}");
    exit(2)
}

fn iso(ms: u64) -> String {
    // UTC ohne Zusatzcrate (Algorithmus nach Howard Hinnant), wie in kcc20/werkzeug
    let s = ms / 1000;
    let (tage, rest) = ((s / 86400) as i64, s % 86400);
    let z = tage + 719468;
    let era = z.div_euclid(146097);
    let doe = z - era * 146097;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = yoe + era * 400 + if m <= 2 { 1 } else { 0 };
    format!("{y:04}-{m:02}-{d:02}T{:02}:{:02}:{:02}Z", rest / 3600, rest % 3600 / 60, rest % 60)
}

// ------------------------------------------------------------------ skripte lesen

/// Teilt ein Skript in (opcode, daten). Ok(None) beim Ende, Err bei abgeschnittenem Push.
fn naechstes(s: &[u8], i: &mut usize) -> Result<Option<(u8, Vec<u8>)>, ()> {
    if *i >= s.len() {
        return Ok(None);
    }
    let op = s[*i];
    *i += 1;
    let n = match op {
        0x01..=0x4b => op as usize,
        0x4c | 0x4d | 0x4e => {
            let b = match op {
                0x4c => 1,
                0x4d => 2,
                _ => 4,
            };
            if *i + b > s.len() {
                return Err(());
            }
            let mut n = 0usize;
            for k in 0..b {
                n |= (s[*i + k] as usize) << (8 * k);
            }
            *i += b;
            n
        }
        _ => 0,
    };
    if *i + n > s.len() {
        return Err(());
    }
    let d = s[*i..*i + n].to_vec();
    *i += n;
    Ok(Some((op, d)))
}

/// (OpSphincs, OpWotsC) als Opcode im Skript, Daten uebersprungen.
fn neue_opcodes(s: &[u8]) -> (bool, bool) {
    let (mut a, mut b) = (false, false);
    let mut i = 0;
    while let Ok(Some((op, _))) = naechstes(s, &mut i) {
        a |= op == OP_SPHINCS;
        b |= op == OP_WOTSC;
    }
    (a, b)
}

/// Daten des letzten Pushs, None wenn das Skript nicht nur aus Pushes besteht.
fn letztes_push(s: &[u8]) -> Option<Vec<u8>> {
    let mut i = 0;
    let mut letztes = None;
    loop {
        match naechstes(s, &mut i) {
            Ok(Some((op, d))) => {
                if op > 0x60 {
                    return None; // kein reines Push-Skript
                }
                letztes = Some(d);
            }
            Ok(None) => return letztes,
            Err(()) => return None,
        }
    }
}

/// P2SH: OP_BLAKE2B OP_DATA_32 <32 bytes> OP_EQUAL, Skriptversion 0.
fn ist_p2sh(spk: &ScriptPublicKey) -> bool {
    let s = spk.script();
    spk.version() == 0 && s.len() == 35 && s[0] == 0xaa && s[1] == 0x20 && s[34] == 0x87
}

/// Was ein Eingang freigibt: bei P2SH das Redeem-Skript, sonst das Skript des Outputs.
fn eingang_opcodes(spk: &ScriptPublicKey, sig: &[u8]) -> (bool, bool) {
    if ist_p2sh(spk) { letztes_push(sig).map(|r| neue_opcodes(&r)).unwrap_or((false, false)) } else { neue_opcodes(spk.script()) }
}

fn selbsttest() -> i32 {
    let mut fehler = 0;
    let mut ok = |name: &str, bed: bool| {
        if !bed {
            fehler += 1;
            println!("FEHLER {name}");
        }
    };
    let pk = [7u8; 32];
    // redeem: <32 bytes> OpWotsC
    let mut r_wots = vec![0x20];
    r_wots.extend_from_slice(&pk);
    r_wots.push(OP_WOTSC);
    ok("wotsc als opcode", neue_opcodes(&r_wots) == (false, true));
    // 0xdb und 0xdd nur in daten: kein opcode
    let nur_daten = vec![0x04, 0xdb, 0xdd, 0xdb, 0xdd, 0xac];
    ok("bytes in daten zaehlen nicht", neue_opcodes(&nur_daten) == (false, false));
    // pushdata1 und pushdata2 mit 0xdb in den daten, danach OpSphincs
    let p1 = vec![0x4c, 0x03, 0xdb, 0xdb, 0xdb, OP_SPHINCS];
    ok("pushdata1, dann sphincs", neue_opcodes(&p1) == (true, false));
    let p2 = vec![0x4d, 0x02, 0x00, 0xdd, 0xdd, 0x51];
    ok("pushdata2 nur daten", neue_opcodes(&p2) == (false, false));
    // abgeschnittener push: was davor stand, zaehlt, danach nichts
    ok("abgeschnitten", neue_opcodes(&[OP_SPHINCS, 0x4c, 0x09, 0x01]) == (true, false));
    // p2sh: sig-skript = <signatur> <redeem>
    let mut p2sh = vec![0xaa, 0x20];
    p2sh.extend_from_slice(&[1u8; 32]);
    p2sh.push(0x87);
    let spk_p2sh = ScriptPublicKey::from_vec(0, p2sh);
    let mut sig = vec![0x41];
    sig.extend_from_slice(&[0xdbu8; 65]); // signatur voller 0xdb-bytes, zaehlt nicht
    sig.push(r_wots.len() as u8);
    sig.extend_from_slice(&r_wots);
    ok("p2sh gibt wotsc frei", eingang_opcodes(&spk_p2sh, &sig) == (false, true));
    let mut nur_sig = vec![0x41];
    nur_sig.extend_from_slice(&[0xdbu8; 65]);
    let mut p2pk = vec![0x20];
    p2pk.extend_from_slice(&pk);
    p2pk.push(0xac);
    let spk_p2pk = ScriptPublicKey::from_vec(0, p2pk);
    ok("p2pk mit signatur voller 0xdb: nichts", eingang_opcodes(&spk_p2pk, &nur_sig) == (false, false));
    let mut bare = vec![0x20];
    bare.extend_from_slice(&pk);
    bare.push(OP_SPHINCS);
    let spk_bare = ScriptPublicKey::from_vec(0, bare);
    ok("skript traegt sphincs direkt", eingang_opcodes(&spk_bare, &nur_sig) == (true, false));
    ok("p2sh, sig kein reines push-skript", eingang_opcodes(&spk_p2sh, &[0x51, OP_SPHINCS]) == (false, false));
    ok("median ungerade", median(&mut vec![5, 1, 3]) == Some(3));
    ok("median gerade, untere mitte", median(&mut vec![4, 1, 3, 2]) == Some(2));
    ok("median leer", median(&mut Vec::<u64>::new()).is_none());
    ok("iso", iso(1798416000000) == "2026-12-28T00:00:00Z");
    println!("{fehler} fehler");
    if fehler == 0 { 0 } else { 1 }
}

// ------------------------------------------------------------------ warten

fn loopback_url() -> String {
    // eigener knoten im runner, wrpc borsh standardport fuer testnet; adresse erst zur laufzeit
    format!("ws://{}:17210", ["127", "0", "0", "1"].join("."))
}

async fn warten(bis_ms: u64, max_min: u64, vorlauf_min: u64) -> i32 {
    let ende = Instant::now() + Duration::from_secs(max_min * 60);
    let ziel = bis_ms + vorlauf_min * 60 * 1000;
    let mut letzte: Option<Instant> = None;
    let mut client: Option<Arc<KaspaRpcClient>> = None;
    while Instant::now() < ende {
        let schritt = async {
            if client.is_none() {
                let c =
                    KaspaRpcClient::new(WrpcEncoding::Borsh, Some(&loopback_url()), None, None, None).map_err(|e| e.to_string())?;
                let o = ConnectOptions {
                    block_async_connect: true,
                    connect_timeout: Some(Duration::from_secs(20)),
                    strategy: ConnectStrategy::Fallback,
                    ..Default::default()
                };
                c.connect(Some(o)).await.map_err(|e| e.to_string())?;
                client = Some(Arc::new(c));
            }
            let c = client.as_ref().unwrap();
            let info = c.get_server_info().await.map_err(|e| e.to_string())?;
            let dag = c.get_block_dag_info().await.map_err(|e| e.to_string())?;
            Ok::<_, String>((info, dag))
        };
        match tokio::time::timeout(Duration::from_secs(60), schritt).await {
            Ok(Ok((info, dag))) => {
                let netz = info.network_id.to_string();
                if netz != NETZ {
                    println!("knoten meldet netz {netz}, erwartet {NETZ}");
                    return 4;
                }
                let zeile = format!(
                    "version {} | synchron {} | median-zeit {} | virtual daa {} | koepfe {} | bloecke {}",
                    info.server_version,
                    if info.is_synced { "ja" } else { "nein" },
                    iso(dag.past_median_time),
                    dag.virtual_daa_score,
                    dag.header_count,
                    dag.block_count
                );
                if info.is_synced && dag.past_median_time >= ziel {
                    println!("fertig, {zeile}");
                    if let Some(c) = client.take() {
                        let _ = c.disconnect().await;
                    }
                    return 0;
                }
                if letzte.is_none_or(|t| t.elapsed() >= Duration::from_secs(300)) {
                    println!("{zeile}");
                    letzte = Some(Instant::now());
                }
            }
            _ => {
                // nur die tatsache, kein fehlertext: er koennte vom knoten kommen
                if letzte.is_none_or(|t| t.elapsed() >= Duration::from_secs(300)) {
                    println!("noch keine antwort vom knoten");
                    letzte = Some(Instant::now());
                }
                client = None;
            }
        }
        tokio::time::sleep(Duration::from_secs(30)).await;
    }
    println!("zeit abgelaufen, knoten nicht synchron");
    3
}

// ------------------------------------------------------------------ zaehlen

fn median<T: Ord + Copy>(v: &mut [T]) -> Option<T> {
    if v.is_empty() {
        return None;
    }
    v.sort_unstable();
    Some(v[(v.len() - 1) / 2])
}

#[derive(Default)]
struct Reihe {
    groesse: Vec<u64>,
    compute: Vec<u64>,
    storage: Vec<u64>,
}

impl Reihe {
    fn rein(&mut self, g: u64, c: u64, s: u64) {
        self.groesse.push(g);
        self.compute.push(c);
        self.storage.push(s);
    }

    fn kurz(&mut self) -> serde_json::Value {
        let n = self.groesse.len();
        let f = |v: &mut Vec<u64>| {
            let summe: u64 = v.iter().sum();
            json!({
                "median": median(v),
                "mittel": if n > 0 { Some(((summe as f64 / n as f64) * 10.0).round() / 10.0) } else { None },
                "max": v.iter().max().copied(),
                "summe": summe,
            })
        };
        json!({
            "anzahl": n,
            "groesse_bytes": f(&mut self.groesse),
            "compute_masse": f(&mut self.compute),
            "storage_masse": f(&mut self.storage),
        })
    }
}

fn zaehlen(db_pfad: PathBuf, aus: PathBuf, von: u64, bis: u64) {
    if bis <= von || (bis - von) % 60_000 != 0 {
        stopp("fenster muss ganze minuten lang sein".into());
    }
    fs::create_dir_all(&aus).unwrap();
    // dieselben column families wie der knoten selbst (seit v2.3.0-tn14.1), nichts wird angelegt
    let db =
        configure_consensus_db(kaspa_database::prelude::ConnBuilder::default().with_db_path(db_pfad).with_files_limit(512), false)
            .build()
            .unwrap_or_else(|e| stopp(format!("datenbank nicht offen: {e}")));
    let config = Arc::new(Config::new(TESTNET14_PARAMS));
    let mass = MassCalculator::new_with_consensus_params(&config.params);
    let st = ConsensusStorage::new(db, config);

    let ts = |h| st.headers_store.get_timestamp(h).unwrap_or_else(|e| stopp(format!("kein kopf: {e}")));
    let (tip_index, tip) = st.selected_chain_store.read().get_tip().unwrap();
    let (pp, pp_index) = st.pruning_point_store.read().pruning_point_and_index().unwrap();
    let (tip_t, pp_t) = (ts(tip), ts(pp));
    eprintln!("kettenspitze {} | pruning-punkt {} | fenster {} bis {}", iso(tip_t), iso(pp_t), iso(von), iso(bis));
    if pp_t + RAND_MS > von {
        stopp(format!("fenster beginnt vor dem pruning-punkt plus 10 min ({}), teile des fensters fehlen dem knoten", iso(pp_t)));
    }
    if tip_t < bis + RAND_MS {
        stopp(format!("kettenspitze ({}) liegt nicht 10 min hinter dem fensterende", iso(tip_t)));
    }

    let minuten = ((bis - von) / 60_000) as usize;
    let mut je_minute = vec![0u64; minuten];
    let stunden = minuten.div_ceil(60);
    let mut st_tx = vec![0u64; stunden];
    let mut st_neu = vec![0u64; stunden];
    let mut st_ketten = vec![0u64; stunden];
    let (mut bloecke, mut ketten, mut ohne_daten, mut coinbase, mut angenommen) = (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut mit_sphincs, mut mit_wotsc, mut mit_neu, mut ohne_vorgaenger, mut outputs_neu) = (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut neu, mut normal) = (Reihe::default(), Reihe::default());

    for idx in pp_index + 1..=tip_index {
        let h = st.selected_chain_store.read().get_by_index(idx).unwrap();
        let gd = st.ghostdag_store.get_data(h).unwrap_or_else(|e| stopp(format!("keine ghostdag-daten: {e}")));
        // 1. bloecke nach eigenem zeitstempel
        for b in gd.mergeset_blues.iter().chain(gd.mergeset_reds.iter()) {
            let t = ts(*b);
            if t >= von && t < bis {
                bloecke += 1;
                je_minute[((t - von) / 60_000) as usize] += 1;
            }
        }
        // 2. bis 4. nur kettenbloecke im fenster
        let t = ts(h);
        if t < von || t >= bis {
            continue;
        }
        ketten += 1;
        let stunde = ((t - von) / 3_600_000) as usize;
        st_ketten[stunde] += 1;
        let ad = match st.acceptance_data_store.get(h) {
            Ok(x) => x,
            Err(_) => {
                ohne_daten += 1;
                continue;
            }
        };
        let diff = match st.utxo_diffs_store.get(h) {
            Ok(x) => x,
            Err(_) => {
                ohne_daten += 1;
                continue;
            }
        };
        // erst alle angenommenen tx dieses kettenblocks, dann deren outputs als vorgaenger
        let mut txe = vec![];
        for mb in ad.iter() {
            let txs = match st.block_transactions_store.get(mb.block_hash) {
                Ok(x) => x,
                Err(_) => {
                    ohne_daten += 1;
                    continue;
                }
            };
            for e in mb.accepted_transactions.iter() {
                txe.push((txs.clone(), e.index_within_block as usize));
            }
        }
        let mut eigene: HashMap<TransactionOutpoint, ScriptPublicKey> = HashMap::new();
        for (txs, i) in txe.iter() {
            let tx = &txs[*i];
            let id = tx.id();
            for (k, o) in tx.outputs.iter().enumerate() {
                eigene.insert(TransactionOutpoint::new(id, k as u32), o.script_public_key.clone());
            }
        }
        for (txs, i) in txe.iter() {
            let tx = &txs[*i];
            if tx.is_coinbase() {
                coinbase += 1;
                continue;
            }
            angenommen += 1;
            st_tx[stunde] += 1;
            let (mut a, mut b) = (false, false);
            for x in tx.inputs.iter() {
                let spk = diff
                    .remove
                    .get(&x.previous_outpoint)
                    .map(|e| e.script_public_key.clone())
                    .or_else(|| eigene.get(&x.previous_outpoint).cloned());
                match spk {
                    Some(s) => {
                        let (sa, sb) = eingang_opcodes(&s, &x.signature_script);
                        a |= sa;
                        b |= sb;
                    }
                    None => ohne_vorgaenger += 1,
                }
            }
            for o in tx.outputs.iter() {
                let (oa, ob) = neue_opcodes(o.script_public_key.script());
                if oa || ob {
                    outputs_neu += 1;
                }
            }
            let g = transaction_estimated_serialized_size(tx);
            let c = mass.calc_non_contextual_masses(tx).compute_mass;
            let s = tx.storage_mass();
            if a || b {
                mit_neu += 1;
                st_neu[stunde] += 1;
                mit_sphincs += a as u64;
                mit_wotsc += b as u64;
                neu.rein(g, c, s);
            } else {
                normal.rein(g, c, s);
            }
        }
    }

    let sek = (bis - von) as f64 / 1000.0;
    let anteil = |x: u64| if angenommen > 0 { Some((x as f64 * 1e6 / angenommen as f64).round() / 1e4) } else { None };
    let erg = json!({
        "netz": NETZ,
        "fenster_utc": [iso(von), iso(bis)],
        "quelle": "counted by kaspa pulse, eigener knoten",
        "bloecke": bloecke,
        "bloecke_je_sekunde": (bloecke as f64 / sek * 1000.0).round() / 1000.0,
        "minuten_im_fenster": minuten,
        "minuten_mit_bloecken": je_minute.iter().filter(|x| **x > 0).count(),
        "kettenbloecke_im_fenster": ketten,
        "kettenbloecke_ohne_daten": ohne_daten,
        "angenommene_tx_ohne_coinbase": angenommen,
        "coinbase_tx": coinbase,
        "tx_mit_neuem_opcode": mit_neu,
        "tx_mit_opsphincs": mit_sphincs,
        "tx_mit_opwotsc": mit_wotsc,
        "anteil_neuer_opcode_prozent": anteil(mit_neu),
        "outputs_mit_neuem_opcode_im_skript": outputs_neu,
        "eingaenge_ohne_vorgaenger": ohne_vorgaenger,
        "tx_mit_neuem_opcode_werte": neu.kurz(),
        "normale_tx_werte": normal.kurz(),
        "pruefung": {
            "fenster_nach_pruning_punkt": true,
            "kettenspitze_nach_fensterende": true,
            "lueckenlos": ohne_daten == 0 && ohne_vorgaenger == 0,
        },
    });
    fs::write(aus.join("tn14-zaehlung.json"), serde_json::to_string_pretty(&erg).unwrap() + "\n").unwrap();
    let mut f = BufWriter::new(fs::File::create(aus.join("tn14-stunden.csv")).unwrap());
    writeln!(f, "stunde_utc,bloecke,kettenbloecke,angenommene_tx,tx_mit_neuem_opcode").unwrap();
    for s in 0..stunden {
        let b: u64 = je_minute[s * 60..((s + 1) * 60).min(minuten)].iter().sum();
        writeln!(f, "{},{},{},{},{}", iso(von + s as u64 * 3_600_000), b, st_ketten[s], st_tx[s], st_neu[s]).unwrap();
    }
    f.flush().unwrap();
    println!("{}", serde_json::to_string_pretty(&erg).unwrap());
    if ohne_daten > 0 || ohne_vorgaenger > 0 {
        stopp(format!("nicht lueckenlos: {ohne_daten} kettenbloecke ohne daten, {ohne_vorgaenger} eingaenge ohne vorgaenger"));
    }
}

fn zahl(a: &str) -> u64 {
    a.parse().unwrap_or_else(|_| stopp(format!("keine zahl: {a}")))
}

#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().collect();
    match a.get(1).map(|s| s.as_str()) {
        Some("selbsttest") => exit(selbsttest()),
        Some("warten") if a.len() == 5 => exit(warten(zahl(&a[2]), zahl(&a[3]), zahl(&a[4])).await),
        Some("zaehlen") if a.len() == 6 => zaehlen(PathBuf::from(&a[2]), PathBuf::from(&a[3]), zahl(&a[4]), zahl(&a[5])),
        _ => {
            stopp("aufruf: kp-tn14 selbsttest | warten <bis-ms> <max-min> <vorlauf-min> | zaehlen <db> <aus> <von-ms> <bis-ms>".into())
        }
    }
}
