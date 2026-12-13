# -*- coding: utf-8 -*-
"""Engine reasoning & SPARQL provenance mandiri (tanpa hardcode logika pajak di Python).

Mendukung dua layout direktori otomatis:
1. Workspace pengembangan (`fatih/`):
   - ontology/kbr_pajak_reasoning.owl
   - ontology/rule_map.json
   - data/export/kbr-data.ttl
2. Repo tim (`kbr_pajak/`):
   - ontology/kbr_pajak_reasoning.owl
   - ontology/rule_map.json
   - knowledge_json/rules/kbr-data.ttl
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import threading
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from owlready2 import ThingClass, World

from src.ontology import BASE_IRI as ONT_BASE_IRI, reason_wajib_pajak
from rdflib import Graph, Namespace, RDF, RDFS

BASE_IRI = "http://www.semanticweb.org/ontology/kbr_pajak#"
SKOS_IRI = "http://www.w3.org/2004/02/skos/core#"

_IBUKOTA_10 = {
    "MEDAN", "PALEMBANG", "JAKARTA", "DKI JAKARTA", "WILAYAH_DKI_JAKARTA",
    "BANDUNG", "KOTA BANDUNG", "SEMARANG", "KOTA SEMARANG", "WILAYAH_KOTA_SEMARANG",
    "SURABAYA", "KOTA SURABAYA", "WILAYAH_KOTA_SURABAYA",
    "DENPASAR", "KOTA DENPASAR", "MANADO", "MAKASSAR", "PONTIANAK",
}
_IBUKOTA_LAIN = {
    "BANDA ACEH", "PADANG", "PEKANBARU", "TANJUNGPINANG", "JAMBI", "BENGKULU",
    "BANDAR LAMPUNG", "PANGKALPINANG", "SERANG", "YOGYAKARTA", "KOTA YOGYAKARTA",
    "MATARAM", "KUPANG", "PALANGKA RAYA", "BANJARMASIN", "SAMARINDA", "TANJUNG SELOR",
    "GORONTALO", "PALU", "MAMUJU", "KENDARI", "TERNATE", "SOFIFI",
    "AMBON", "MANOKWARI", "JAYAPURA",
}


def _resolve_nppn_wilayah(val: Optional[str]) -> str:
    if not val:
        return "Daerah_Lain"
    norm = val.strip().upper().replace("-", " ")
    if norm in ("10_IBUKOTA_PROVINSI", "IBUKOTA_PROVINSI_LAIN", "DAERAH_LAIN"):
        return {
            "10_IBUKOTA_PROVINSI": "10_IbuKota_Provinsi",
            "IBUKOTA_PROVINSI_LAIN": "IbuKota_Provinsi_Lain",
            "DAERAH_LAIN": "Daerah_Lain",
        }[norm]
    clean = norm.replace("WILAYAH_", "").replace("PROVINSI ", "").replace("KOTA_", "").replace("KABUPATEN ", "").replace("_", " ").strip()
    if norm in _IBUKOTA_10 or clean in _IBUKOTA_10:
        return "10_IbuKota_Provinsi"
    if clean in _IBUKOTA_LAIN:
        return "IbuKota_Provinsi_Lain"
    return "Daerah_Lain"


@dataclass(frozen=True)
class BackendPaths:
    root: Path
    reasoning_owl: Path
    rule_map_json: Path
    build_report_json: Path
    full_ttl: Path
    ter_ttl: Path
    kbli_ttl: Path
    perda_ttl: Path


def resolve_paths(base_dir: Optional[Path] = None) -> BackendPaths:
    """Temukan path artefak ontologi secara otomatis untuk fatih/ maupun kbr_pajak/."""
    env_root = os.environ.get("KBR_PROJECT_ROOT")
    root = Path(env_root).resolve() if env_root else (base_dir or Path(__file__).resolve().parents[1])

    reasoning_owl = Path(
        os.environ.get("KBR_REASONING_OWL") or (root / "ontology" / "kbr_pajak_reasoning.owl")
    )
    rule_map_json = Path(
        os.environ.get("KBR_RULE_MAP_JSON") or (root / "ontology" / "rule_map.json")
    )
    build_report_json = root / "ontology" / "ontology_build_report.json"
    ter_ttl = Path(os.environ.get("KBR_TER_TTL") or (root / "ontology" / "kbr_ter_pph21.ttl"))
    kbli_ttl = Path(os.environ.get("KBR_KBLI_TTL") or (root / "ontology" / "kbr_kbli.ttl"))
    perda_ttl = Path(os.environ.get("KBR_PERDA_TTL") or (root / "ontology" / "kbr-perda-rates.ttl"))

    env_ttl = os.environ.get("KBR_FULL_TTL")
    if env_ttl:
        full_ttl = Path(env_ttl)
    elif (root / "data" / "export" / "kbr-data.ttl").exists():
        full_ttl = root / "data" / "export" / "kbr-data.ttl"
    else:
        full_ttl = root / "knowledge_json" / "rules" / "kbr-data.ttl"

    return BackendPaths(
        root=root,
        reasoning_owl=reasoning_owl,
        rule_map_json=rule_map_json,
        build_report_json=build_report_json,
        full_ttl=full_ttl,
        ter_ttl=ter_ttl,
        kbli_ttl=kbli_ttl,
        perda_ttl=perda_ttl,
    )


class KBRReasoningEngine:
    """Menjalankan HermiT pada World() terisolasi per-request dan query SPARQL ter-cache."""

    def __init__(self, paths: Optional[BackendPaths] = None) -> None:
        self.paths = paths or resolve_paths()
        self._rdf_graph: Optional[Graph] = None
        self._ter_graph: Optional[Graph] = None
        self._kbli_graph: Optional[Graph] = None
        self._perda_graph: Optional[Graph] = None
        self._rdf_lock = threading.Lock()
        self._reasoner_lock = threading.Lock()
        self._onto_lock = threading.RLock()
        self._onto_graph: Optional[Graph] = None
        self._ptkp_cache: Optional[Dict[str, dict]] = None
        self._tarif_prog_cache: Optional[List[Tuple[float, float]]] = None
        self._regions_cache: Optional[List[dict]] = None
        self._kbli_cache: Dict[str, Optional[dict]] = {}
        self._pemda_cache: Dict[str, Optional[dict]] = {}
        self._options_cache: Optional[Dict[str, Any]] = None
        # Cache hasil reasoning per profil (hash) — mempercepat request berulang.
        self._cache: Dict[str, dict] = {}
        self._cache_order: List[str] = []
        self._cache_lock = threading.Lock()
        self._cache_max = 128
        self._cache_hits = 0
        self._cache_misses = 0
        self._reason_calls = 0
        self._miss_lat_ms: deque = deque(maxlen=200)
        self._hit_lat_ms: deque = deque(maxlen=200)
        self._started_at = time.time()
        self._catalog_cache: Optional[Dict[str, Any]] = None
        self._warmup_ms: Optional[float] = None
        self._cache_file = os.environ.get("KBR_CACHE_FILE")
        if self._cache_file:
            self._load_cache_file()

    def get_ontology_graph(self) -> Graph:
        """Parse `kbr_pajak_reasoning.owl` dengan rdflib untuk lookup cepat (PTKP, tarif)."""
        with self._onto_lock:
            if self._onto_graph is None:
                if not self.paths.reasoning_owl.exists():
                    raise FileNotFoundError(f"File ontologi tidak ditemukan: {self.paths.reasoning_owl}")
                g = Graph()
                g.parse(str(self.paths.reasoning_owl), format="xml")
                self._onto_graph = g
            return self._onto_graph

    def get_ptkp_table(self) -> Dict[str, dict]:
        """Tabel PTKP (TK/0 … K/3) langsung dari ontologi (individu kelas PTKP)."""
        with self._onto_lock:
            if self._ptkp_cache is not None:
                return self._ptkp_cache
            g = self.get_ontology_graph()
            q = f"""
            PREFIX kbr: <{BASE_IRI}>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
            SELECT ?ind ?lbl ?jdl ?nominal WHERE {{
              ?ind rdf:type/rdfs:subClassOf* kbr:PTKP ;
                   kbr:hasNominalRupiah ?nominal .
              OPTIONAL {{ ?ind rdfs:label ?lbl . }}
              OPTIONAL {{ ?ind kbr:hasJudul ?jdl . }}
            }}
            """
            table: Dict[str, dict] = {}
            for row in g.query(q):
                raw_lbl = str(row.jdl or row.lbl or str(row.ind).split("#")[-1])
                status = raw_lbl.replace("PTKP", "").strip()
                if status.startswith("PTKP_"):
                    parts = status.split("_")
                    if len(parts) == 3:
                        status = f"{parts[1]}/{parts[2]}"
                table[status] = {"status": status, "nominal": float(row.nominal)}
            self._ptkp_cache = table
            return table

    def get_tarif_progresif(self) -> List[Tuple[float, float]]:
        """(persen, batas_atas) 5 lapis Pasal 17 dari ontologi; batas bawah implisit."""
        with self._onto_lock:
            if self._tarif_prog_cache is not None:
                return self._tarif_prog_cache
            g = self.get_ontology_graph()
            q = f"""
            PREFIX kbr: <{BASE_IRI}>
            SELECT ?pct WHERE {{
              ?t a kbr:TarifProgresif ;
                 kbr:hasTarifPersen ?pct .
              FILTER(CONTAINS(STR(?t), "Tarif_PPhOP_Layer"))
            }}
            """
            pcts = sorted(float(r.pct) for r in g.query(q))
            batas = [60_000_000.0, 250_000_000.0, 500_000_000.0, 5_000_000_000.0, float("inf")]
            self._tarif_prog_cache = list(zip(pcts, batas)) if len(pcts) == 5 else [
                (5.0, 60_000_000.0), (15.0, 250_000_000.0), (25.0, 500_000_000.0),
                (30.0, 5_000_000_000.0), (35.0, float("inf")),
            ]
            return self._tarif_prog_cache

    def list_regions(self) -> List[dict]:
        """390 Pemda kanonik + zona NPPN + tarif PBB-P2 umum + NJOPTKP + jumlah Perda."""
        if self._regions_cache is not None:
            return self._regions_cache
        g = self.get_perda_graph()
        if g is None:
            raise FileNotFoundError(f"File Perda tidak ditemukan: {self.paths.perda_ttl}")
        base = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        """
        regions: Dict[str, dict] = {}
        q_pemda = base + """
        SELECT ?pid ?lbl ?tk ?nppn (COUNT(DISTINCT ?perda) AS ?jml) WHERE {
          ?p a kbr:PemdaDaerah ;
             kbr:hasPemdaId ?pid ;
             rdfs:label ?lbl ;
             kbr:hasTingkatPemda ?tk ;
             kbr:kelompokWilayahNPPN ?nppn .
          OPTIONAL { ?p kbr:memilikiPerda ?perda . }
        } GROUP BY ?pid ?lbl ?tk ?nppn
        """
        for r in g.query(q_pemda):
            regions[str(r.pid)] = {
                "pemda_id": str(r.pid),
                "nama_daerah": str(r.lbl),
                "tingkat": str(r.tk),
                "zona_nppn": str(r.nppn),
                "jumlah_perda": int(r.jml),
                "tarif_pbb_persen": None,
                "njoptkp": None,
                "catatan_pbb": None,
            }
        q_rates = base + """
        SELECT ?pid ?jk ?pct ?nom WHERE {
          ?r kbr:untukPemda ?p ;
             kbr:hasJenisPajakDaerah ?jk .
          ?p kbr:hasPemdaId ?pid .
          OPTIONAL { ?r kbr:hasTarifPersen ?pct . }
          OPTIONAL { ?r kbr:hasNominalRupiah ?nom . }
        }
        """
        for r in g.query(q_rates):
            pid, jk = str(r.pid), str(r.jk)
            reg = regions.get(pid)
            if reg is None:
                continue
            if jk == "PBB_P2" and r.pct is not None:
                reg["tarif_pbb_persen"] = float(r.pct)
            elif jk == "PBB_P2_Khusus":
                reg["catatan_pbb"] = "Tarif umum PBB-P2 tidak terekstrak; hanya tarif khusus (lahan produksi pangan/ternak) tersedia."
            elif jk == "NJOPTKP" and r.nom is not None:
                reg["njoptkp"] = float(r.nom)
        self._regions_cache = [regions[k] for k in sorted(regions)]
        return self._regions_cache

    def get_graph(self) -> Graph:
        with self._rdf_lock:
            if self._rdf_graph is None:
                if not self.paths.full_ttl.exists():
                    raise FileNotFoundError(f"File RDF tidak ditemukan: {self.paths.full_ttl}")
                g = Graph()
                g.parse(str(self.paths.full_ttl), format="turtle")
                self._rdf_graph = g
            return self._rdf_graph

    def get_ter_graph(self) -> Optional[Graph]:
        with self._rdf_lock:
            if self._ter_graph is None and self.paths.ter_ttl.exists():
                g = Graph()
                g.parse(str(self.paths.ter_ttl), format="turtle")
                self._ter_graph = g
            return self._ter_graph

    def get_kbli_graph(self) -> Optional[Graph]:
        with self._rdf_lock:
            if self._kbli_graph is None and self.paths.kbli_ttl.exists():
                g = Graph()
                g.parse(str(self.paths.kbli_ttl), format="turtle")
                self._kbli_graph = g
            return self._kbli_graph

    def get_perda_graph(self) -> Optional[Graph]:
        with self._rdf_lock:
            if self._perda_graph is None and self.paths.perda_ttl.exists():
                g = Graph()
                g.parse(str(self.paths.perda_ttl), format="turtle")
                self._perda_graph = g
            return self._perda_graph

    def health(self) -> dict:
        report = {}
        if self.paths.build_report_json.exists():
            report = json.loads(self.paths.build_report_json.read_text(encoding="utf-8"))
        return {
            "status": "ok" if self.paths.reasoning_owl.exists() else "degraded",
            "reasoning_owl_exists": self.paths.reasoning_owl.exists(),
            "full_ttl_exists": self.paths.full_ttl.exists(),
            "ter_ttl_exists": self.paths.ter_ttl.exists(),
            "kbli_ttl_exists": self.paths.kbli_ttl.exists(),
            "perda_ttl_exists": self.paths.perda_ttl.exists(),
            "rdf_loaded_in_memory": self._rdf_graph is not None,
            "rdf_triples": len(self._rdf_graph) if self._rdf_graph is not None else None,
            "reasoning_classes": report.get("reasoning_classes"),
            "reasoning_individuals": report.get("reasoning_individuals"),
            "swrl_rules": report.get("swrl_rules"),
            "full_rules_exported": report.get("full_rules_exported"),
            "cache_entries": len(self._cache),
            "cache_file": bool(self._cache_file),
            "cache_hits": self._cache_hits,
            "cache_misses": self._cache_misses,
        }

    def warmup(self) -> dict:
        """Muat artefak berat sekali di awal agar request pertama tidak menanggung cold start."""
        t0 = time.perf_counter()
        out = {}
        for name, fn in (
            ("catalog", self.get_catalog),
            ("ptkp", self.get_ptkp_table),
            ("tarif_progresif", self.get_tarif_progresif),
            ("regions", self.list_regions),
            ("options", self.get_options),
            ("kbli_graph", self.get_kbli_graph),
            ("ter_graph", self.get_ter_graph),
            ("perda_graph", self.get_perda_graph),
            ("ontology_graph", self.get_ontology_graph),
        ):
            s = time.perf_counter()
            try:
                fn()
                out[name] = round((time.perf_counter() - s) * 1000.0, 1)
            except Exception as exc:  # artefak opsional
                out[name] = f"SKIP: {exc}"
        self._warmup_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        out["total"] = self._warmup_ms
        return out

    def metrics(self) -> dict:
        """Metrik runtime: cache, latensi (p50/p95/maks), dan uptime."""
        def _pct(values, p):
            if not values:
                return None
            xs = sorted(values)
            k = max(0, min(len(xs) - 1, int(round((p / 100.0) * (len(xs) - 1)))))
            return round(xs[k], 2)

        miss = list(self._miss_lat_ms)
        hit = list(self._hit_lat_ms)
        total = self._cache_hits + self._cache_misses
        return {
            "uptime_seconds": round(time.time() - self._started_at, 1),
            "warmup_ms": self._warmup_ms,
            "reason_calls": self._reason_calls,
            "cache": {
                "entries": len(self._cache),
                "capacity": self._cache_max,
                "hits": self._cache_hits,
                "misses": self._cache_misses,
                "hit_rate": round(self._cache_hits / total, 4) if total else 0.0,
            },
            "latency_ms": {
                "cache_miss": {
                    "samples": len(miss),
                    "p50": _pct(miss, 50),
                    "p95": _pct(miss, 95),
                    "max": round(max(miss), 2) if miss else None,
                },
                "cache_hit": {
                    "samples": len(hit),
                    "p50": _pct(hit, 50),
                    "p95": _pct(hit, 95),
                    "max": round(max(hit), 2) if hit else None,
                },
            },
        }

    def _cache_get(self, key: str) -> Optional[dict]:
        with self._cache_lock:
            hit = self._cache.get(key)
            if hit is None:
                self._cache_misses += 1
                return None
            self._cache_hits += 1
            return copy.deepcopy(hit)

    def _cache_put(self, key: str, value: dict) -> None:
        with self._cache_lock:
            if key not in self._cache:
                self._cache_order.append(key)
            self._cache[key] = copy.deepcopy(value)
            while len(self._cache_order) > self._cache_max:
                old = self._cache_order.pop(0)
                self._cache.pop(old, None)
            self._save_cache_file_locked()

    def _load_cache_file(self) -> None:
        """Muat cache dari disk (opsional, `KBR_CACHE_FILE`) agar restart tidak kehilangan hasil."""
        try:
            path = Path(self._cache_file)
            if not path.exists():
                return
            data = json.loads(path.read_text(encoding="utf-8"))
            entries = data.get("entries") or {}
            for key, value in entries.items():
                self._cache[key] = value
                self._cache_order.append(key)
            while len(self._cache_order) > self._cache_max:
                self._cache.pop(self._cache_order.pop(0), None)
        except Exception:
            self._cache = {}
            self._cache_order = []

    def _save_cache_file_locked(self) -> None:
        if not self._cache_file:
            return
        try:
            path = Path(self._cache_file)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"entries": self._cache}, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
        except Exception:
            pass

    def lookup_pemda(self, pemda_id: str) -> Optional[dict]:
        safe = re.sub(r"[^A-Za-z0-9_]", "_", (pemda_id or "").strip().upper())
        if not safe:
            return None
        if safe in self._pemda_cache:
            return self._pemda_cache[safe]
        g = self.get_perda_graph()
        if g is None:
            return None
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT ?p ?lbl ?tk ?isDki ?nppn ?jk ?pct ?nom ?doc ?loc ?quote ?isPerub
        WHERE {{
          ?p a kbr:PemdaDaerah ;
             kbr:hasPemdaId "{safe}"^^xsd:string ;
             rdfs:label ?lbl ;
             kbr:hasTingkatPemda ?tk ;
             kbr:isDKIJakarta ?isDki ;
             kbr:kelompokWilayahNPPN ?nppn .
          OPTIONAL {{
            ?r kbr:untukPemda ?p ;
               kbr:hasJenisPajakDaerah ?jk ;
               kbr:hasDocumentId ?doc ;
               kbr:hasSourceLocator ?loc ;
               kbr:hasSourceQuote ?quote ;
               kbr:isPerdaPerubahan ?isPerub .
            OPTIONAL {{ ?r kbr:hasTarifPersen ?pct . }}
            OPTIONAL {{ ?r kbr:hasNominalRupiah ?nom . }}
          }}
        }}
        ORDER BY ?jk
        """
        meta = None
        tarif_daerah: Dict[str, dict] = {}
        for r in g.query(q):
            if meta is None:
                meta = {
                    "pemda_id": safe,
                    "nama_resmi": str(r.lbl),
                    "tingkat": str(r.tk),
                    "is_dki_jakarta": bool(r.isDki),
                    "nppn_wilayah_kelompok": str(r.nppn),
                }
            if r.jk is not None:
                tarif_daerah[str(r.jk)] = {
                    "tarif_persen": float(r.pct) if r.pct is not None else None,
                    "nominal_idr": float(r.nom) if r.nom is not None else None,
                    "document_id": str(r.doc),
                    "source_locator": str(r.loc),
                    "source_quote": str(r.quote),
                    "is_perda_perubahan": bool(r.isPerub),
                }
        if meta is None:
            return None
        meta["tarif_daerah"] = tarif_daerah
        return meta

    def search_pemda(self, query: str = "", tingkat: Optional[str] = None, limit: int = 30) -> List[dict]:
        g = self.get_perda_graph()
        if g is None:
            raise FileNotFoundError(f"File Perda rates RDF tidak ditemukan: {self.paths.perda_ttl}")
        filters = []
        if query:
            safe_q = query.replace("\\", "\\\\").replace('"', '\\"').strip()
            filters.append(f'FILTER(CONTAINS(LCASE(STR(?lbl)), LCASE("{safe_q}")) || CONTAINS(LCASE(STR(?pid)), LCASE("{safe_q}")))')
        if tingkat:
            safe_t = tingkat.strip().upper()
            filters.append(f'FILTER(STR(?tk) = "{safe_t}")')
        flt = "\n          ".join(filters)
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?pid ?lbl ?tk ?isDki ?nppn
        WHERE {{
          ?p a kbr:PemdaDaerah ;
             kbr:hasPemdaId ?pid ;
             rdfs:label ?lbl ;
             kbr:hasTingkatPemda ?tk ;
             kbr:isDKIJakarta ?isDki ;
             kbr:kelompokWilayahNPPN ?nppn .
          {flt}
        }}
        ORDER BY ?pid
        LIMIT {max(1, min(int(limit), 400))}
        """
        return [
            {
                "pemda_id": str(r.pid),
                "nama_resmi": str(r.lbl),
                "tingkat": str(r.tk),
                "is_dki_jakarta": bool(r.isDki),
                "nppn_wilayah_kelompok": str(r.nppn),
            }
            for r in g.query(q)
        ]

    def lookup_kbli(self, kode_kbli: str) -> Optional[dict]:
        safe = re.sub(r"[^0-9]", "", (kode_kbli or "").strip())
        if not safe:
            return None
        if safe in self._kbli_cache:
            return self._kbli_cache[safe]
        g = self.get_kbli_graph()
        if g is None:
            return None
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX skos: <{SKOS_IRI}>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT ?c ?label ?p1 ?p2 ?p3 ?pem1 ?pem2 ?pem3 ?bad1 ?bad2 ?bad3 ?isTA ?taLamp ?taProv ?taExDki ?isPionir ?pSektor ?pSub ?isPK ?pkProv ?pkExDki ?job
        WHERE {{
          ?c a skos:Concept ;
             skos:notation "{safe}"^^xsd:string ;
             skos:prefLabel ?label .
          OPTIONAL {{ ?c kbr:nppn_OP_10IbuKota ?p1 . }}
          OPTIONAL {{ ?c kbr:nppn_OP_IbuKotaLain ?p2 . }}
          OPTIONAL {{ ?c kbr:nppn_OP_DaerahLain ?p3 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_OP_10IbuKota ?pem1 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_OP_IbuKotaLain ?pem2 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_OP_DaerahLain ?pem3 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_Badan_10IbuKota ?bad1 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_Badan_IbuKotaLain ?bad2 . }}
          OPTIONAL {{ ?c kbr:nppn_Pemeriksaan_Badan_DaerahLain ?bad3 . }}
          OPTIONAL {{ ?c kbr:isTaxAllowanceKBLI ?isTA . }}
          OPTIONAL {{ ?c kbr:taxAllowanceLampiran ?taLamp . }}
          OPTIONAL {{ ?c kbr:taxAllowanceProvinsi ?taProv . }}
          OPTIONAL {{ ?c kbr:taxAllowanceKecualiDKI ?taExDki . }}
          OPTIONAL {{ ?c kbr:isIndustriPionirKBLI ?isPionir . }}
          OPTIONAL {{ ?c kbr:industriPionirSektor ?pSektor . }}
          OPTIONAL {{ ?c kbr:industriPionirSubkode ?pSub . }}
          OPTIONAL {{ ?c kbr:isIndustriPadatKaryaKBLI ?isPK . }}
          OPTIONAL {{ ?c kbr:padatKaryaProvinsi ?pkProv . }}
          OPTIONAL {{ ?c kbr:padatKaryaKecualiDKI ?pkExDki . }}
          OPTIONAL {{ ?c kbr:terkaitJenisPekerjaan ?job . }}
        }}
        LIMIT 1
        """
        for r in g.query(q):
            result = {
                "kode_kbli": safe,
                "uri": str(r.c),
                "uraian": str(r.label),
                "nppn_op": {
                    "10_IbuKota_Provinsi": float(r.p1) if r.p1 is not None else None,
                    "IbuKota_Provinsi_Lain": float(r.p2) if r.p2 is not None else None,
                    "Daerah_Lain": float(r.p3) if r.p3 is not None else None,
                },
                "nppn_pemeriksaan_op": {
                    "10_IbuKota_Provinsi": float(r.pem1) if r.pem1 is not None else None,
                    "IbuKota_Provinsi_Lain": float(r.pem2) if r.pem2 is not None else None,
                    "Daerah_Lain": float(r.pem3) if r.pem3 is not None else None,
                },
                "nppn_pemeriksaan_badan": {
                    "10_IbuKota_Provinsi": float(r.bad1) if r.bad1 is not None else None,
                    "IbuKota_Provinsi_Lain": float(r.bad2) if r.bad2 is not None else None,
                    "Daerah_Lain": float(r.bad3) if r.bad3 is not None else None,
                },
                "tax_allowance": {
                    "eligible_kbli": bool(r.isTA) if r.isTA is not None else False,
                    "lampiran": str(r.taLamp) if r.taLamp is not None else None,
                    "provinsi_syarat": str(r.taProv) if r.taProv is not None else None,
                    "kecuali_dki": bool(r.taExDki) if r.taExDki is not None else False,
                },
                "industri_pionir": {
                    "eligible_kbli": bool(r.isPionir) if r.isPionir is not None else False,
                    "sektor": str(r.pSektor) if r.pSektor is not None else None,
                    "subkode": str(r.pSub) if r.pSub is not None else None,
                },
                "industri_padat_karya": {
                    "eligible_kbli": bool(r.isPK) if r.isPK is not None else False,
                    "provinsi_syarat": str(r.pkProv) if r.pkProv is not None else None,
                    "kecuali_dki": bool(r.pkExDki) if r.pkExDki is not None else False,
                },
                "terkait_jenis_pekerjaan": str(r.job).split("#")[-1] if r.job is not None else None,
                "is_jasa_konstruksi": safe.startswith(("41", "42", "43")),
            }
            self._kbli_cache[safe] = result
            return result
        self._kbli_cache[safe] = None
        return None

    def search_kbli(self, query: str = "", limit: int = 20) -> List[dict]:
        g = self.get_kbli_graph()
        if g is None:
            raise FileNotFoundError(f"File KBLI SKOS tidak ditemukan: {self.paths.kbli_ttl}")
        safe_q = (query or "").replace("\\", "\\\\").replace('"', '\\"').strip()
        flt = f'FILTER(CONTAINS(LCASE(STR(?label)), LCASE("{safe_q}")) || CONTAINS(STR(?code), "{safe_q}"))' if safe_q else ""
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX skos: <{SKOS_IRI}>
        SELECT ?code ?label ?p1 ?isTA ?isPionir ?isPK
        WHERE {{
          ?c a skos:Concept ;
             skos:notation ?code ;
             skos:prefLabel ?label .
          OPTIONAL {{ ?c kbr:nppn_OP_10IbuKota ?p1 . }}
          OPTIONAL {{ ?c kbr:isTaxAllowanceKBLI ?isTA . }}
          OPTIONAL {{ ?c kbr:isIndustriPionirKBLI ?isPionir . }}
          OPTIONAL {{ ?c kbr:isIndustriPadatKaryaKBLI ?isPK . }}
          {flt}
        }}
        ORDER BY ?code
        LIMIT {max(1, min(int(limit), 100))}
        """
        return [
            {
                "kode_kbli": str(r.code),
                "uraian": str(r.label),
                "nppn_10ibukota": float(r.p1) if r.p1 is not None else None,
                "is_tax_allowance": bool(r.isTA) if r.isTA is not None else False,
                "is_industri_pionir": bool(r.isPionir) if r.isPionir is not None else False,
                "is_industri_padat_karya": bool(r.isPK) if r.isPK is not None else False,
                "is_jasa_konstruksi": str(r.code).startswith(("41", "42", "43")),
            }
            for r in g.query(q)
        ]

    def lookup_ter_rate(self, kategori: str, bruto: float) -> Optional[dict]:
        g = self.get_ter_graph()
        if g is None:
            return None
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT ?order ?minB ?maxB ?rate ?loc
        WHERE {{
          ?b a kbr:BracketTER_PPh21 ;
             kbr:hasKategoriTER "{kategori}"^^xsd:string ;
             kbr:hasUrutanBracket ?order ;
             kbr:hasTarifPersen ?rate ;
             kbr:hasSourceLocator ?loc .
          OPTIONAL {{ ?b kbr:hasBatasBawahEksklusif ?minB . }}
          OPTIONAL {{ ?b kbr:hasBatasAtasInklusif ?maxB . }}
          FILTER((!BOUND(?minB) || {float(bruto)} > xsd:decimal(?minB))
                 && (!BOUND(?maxB) || {float(bruto)} <= xsd:decimal(?maxB)))
        }}
        LIMIT 1
        """
        for r in g.query(q):
            return {
                "kategori": kategori,
                "bracket_order": int(r.order),
                "min_exclusive": float(r.minB) if r.minB is not None else 0.0,
                "max_inclusive": float(r.maxB) if r.maxB is not None else None,
                "tarif_persen": float(r.rate),
                "source_locator": str(r.loc),
            }
        return None

    def get_catalog(self) -> Dict[str, Any]:
        if self._catalog_cache is None:
            if not self.paths.rule_map_json.exists():
                raise FileNotFoundError(f"rule_map.json tidak ditemukan: {self.paths.rule_map_json}")
            self._catalog_cache = json.loads(self.paths.rule_map_json.read_text(encoding="utf-8"))
        return self._catalog_cache

    def get_preset_scenarios(self) -> Dict[str, Any]:
        if not self.paths.build_report_json.exists():
            return {}
        data = json.loads(self.paths.build_report_json.read_text(encoding="utf-8"))
        return data.get("inferred_scenarios", {})

    def get_options(self) -> Dict[str, Any]:
        """Ambil daftar pilihan JenisPekerjaan & WilayahDaerah langsung dari ontologi OWL."""
        if self._options_cache is not None:
            return self._options_cache
        if not self.paths.reasoning_owl.exists():
            raise FileNotFoundError(f"File ontologi tidak ditemukan: {self.paths.reasoning_owl}")
        w = World()
        onto = w.get_ontology(str(self.paths.reasoning_owl)).load()
        jobs = []
        for j in sorted(onto.JenisPekerjaan.instances(), key=lambda x: x.name):
            cats = sorted(c.name for c in j.is_a if isinstance(c, ThingClass) and c.name != "JenisPekerjaan")
            jobs.append({
                "id": j.name,
                "label": j.label[0] if j.label else j.name,
                "kategori": cats[0] if cats else "JenisPekerjaan",
            })
        regions = [
            {"id": r.name, "label": r.label[0] if r.label else r.name}
            for r in sorted(onto.WilayahDaerah.instances(), key=lambda x: x.name)
        ]
        final_objects = []
        for f in sorted(onto.ObjekPenghasilanFinal.instances(), key=lambda x: x.name):
            cats = sorted(c.name for c in f.is_a if isinstance(c, ThingClass) and c.name != "ObjekPenghasilanFinal")
            final_objects.append({
                "id": f.name,
                "label": f.label[0] if f.label else f.name,
                "kategori": cats[0] if cats else "ObjekPenghasilanFinal",
            })
        self._options_cache = {"jobs": jobs, "regions": regions, "final_income_objects": final_objects}
        return self._options_cache
    def _resolve_ter_kategori_from_props(self, wp_kind: str, props: Dict[str, Any]) -> Optional[str]:
        if wp_kind != "OrangPribadi" and "hasPenghasilanBrutoBulanan" not in props:
            return None
        ptkp = str(props.get("memilikiStatusPTKP") or "")
        if ptkp:
            ptkp = ptkp.replace("PTKP_", "")
            if ptkp in ("TK_0", "TK_1", "K_0"):
                return "TER_A"
            if ptkp in ("TK_2", "TK_3", "K_1", "K_2"):
                return "TER_B"
            if ptkp == "K_3":
                return "TER_C"
        is_k = bool(props.get("isKawin", False))
        tg = min(3, max(0, int(props.get("hasJumlahTanggungan", 0) or 0)))
        if (not is_k and tg <= 1) or (is_k and tg == 0):
            return "TER_A"
        if is_k and tg >= 3:
            return "TER_C"
        return "TER_B"

    def reason(
        self,
        wp_id: str,
        wp_kind: str,
        props: Dict[str, Any],
        *,
        entities: Optional[Dict[str, Any]] = None,
    ) -> dict:
        """Evaluasi profil Wajib Pajak dengan OWL Modular + Hybrid HermiT & W3C SWRL + SPARQL SELECT."""
        if not self.paths.reasoning_owl.exists():
            raise FileNotFoundError(f"File ontologi tidak ditemukan: {self.paths.reasoning_owl}")

        # 1. Materialisasi lookup referensi (Perda, KBLI, TER) sebelum reasoning (tanpa perhitungan pajak di Python)
        effective_props = dict(props)
        effective_entities = copy.deepcopy(entities or {})
        perda_info = None
        pbb_meta: Dict[str, Any] = {}

        if effective_props.get("pemdaId"):
            perda_info = self.lookup_pemda(str(effective_props["pemdaId"]))
            if perda_info:
                pid_up = perda_info["pemda_id"]
                if not effective_props.get("berdomisiliDi"):
                    pilot_map = {
                        "PROV_DKI_JAKARTA": "Wilayah_DKI_Jakarta",
                        "PROV_JAWA_BARAT": "Wilayah_Jawa_Barat",
                        "KOTA_SURABAYA": "Wilayah_Kota_Surabaya",
                        "KOTA_SEMARANG": "Wilayah_Kota_Semarang",
                        "PROV_BALI": "Wilayah_Prov_Bali",
                    }
                    effective_props["berdomisiliDi"] = pilot_map.get(pid_up, "Wilayah_Nasional_NonDKI")
                if wp_kind == "OrangPribadi" and not effective_props.get("kelompokWilayahNPPN"):
                    effective_props["kelompokWilayahNPPN"] = perda_info["nppn_wilayah_kelompok"]

                td = perda_info.get("tarif_daerah") or {}
                pilot_regions = {"PROV_DKI_JAKARTA", "KOTA_SURABAYA", "KOTA_SEMARANG"}
                if effective_props.get("isMemilikiObjekPBB") and not effective_entities.get("objek_pbb"):
                    if "hasNJOPTKP_PBB" in effective_props and effective_props["hasNJOPTKP_PBB"] is not None:
                        njoptkp_sumber = "input_pengguna"
                        njoptkp_val = float(effective_props["hasNJOPTKP_PBB"])
                    elif (td.get("NJOPTKP") or {}).get("nominal_idr") is not None:
                        njoptkp_val = float((td.get("NJOPTKP") or {})["nominal_idr"])
                        effective_props["hasNJOPTKP_PBB"] = njoptkp_val
                        njoptkp_sumber = "perda"
                    else:
                        njoptkp_val = 10_000_000.0
                        effective_props["hasNJOPTKP_PBB"] = njoptkp_val
                        njoptkp_sumber = "default_10jt"

                    if pid_up not in pilot_regions:
                        pbb_entry = td.get("PBB_P2")
                        if pbb_entry and pbb_entry.get("tarif_persen") is not None and "hasTarifPBBP2Input" not in effective_props:
                            effective_props["hasTarifPBBP2Input"] = float(pbb_entry["tarif_persen"])
                            pbb_meta = {
                                "pbb_pemda_tarif_persen": float(pbb_entry["tarif_persen"]),
                                "pbb_pemda_njoptkp_idr": njoptkp_val,
                                "pbb_njoptkp_sumber": njoptkp_sumber,
                                "pbb_status": "INDIKATIF" if njoptkp_sumber == "default_10jt" else "TERVERIFIKASI_PERDA",
                            }
                        elif td.get("PBB_P2_Khusus") and not pbb_entry and "hasTarifPBBP2Input" not in effective_props:
                            effective_props["isPBBTarifTidakTerekstrak"] = True
                            pbb_meta = {"pbb_status": "TARIF_UMUM_TIDAK_TEREKSTRAK"}

                # Suntikkan tarif Perda default ke entitas eksplisit HKPD bila belum diisi pengguna
                for po in effective_entities.get("objek_pbb") or []:
                    if str(po.get("jenis", "P2")).upper() == "P2":
                        if pid_up not in pilot_regions and po.get("tarif_persen") is None and (td.get("PBB_P2") or {}).get("tarif_persen") is not None:
                            po["tarif_persen"] = float(td["PBB_P2"]["tarif_persen"])
                        if po.get("njoptkp") is None and (td.get("NJOPTKP") or {}).get("nominal_idr") is not None:
                            po["njoptkp"] = float(td["NJOPTKP"]["nominal_idr"])
                for bp in effective_entities.get("properti_bphtb") or []:
                    if bp.get("tarif_persen") is None and (td.get("BPHTB") or {}).get("tarif_persen") is not None:
                        bp["tarif_persen"] = float(td["BPHTB"]["tarif_persen"])
                    if bp.get("npoptkp") is None:
                        key_np = "NPOPTKP_WARIS" if bp.get("perolehan_waris_hibah") else "NPOPTKP_UMUM"
                        if (td.get(key_np) or {}).get("nominal_idr") is not None:
                            bp["npoptkp"] = float(td[key_np]["nominal_idr"])
                for kd in effective_entities.get("kendaraan") or []:
                    if kd.get("tarif_pkb_persen") is None and (td.get("PKB") or {}).get("tarif_persen") is not None:
                        kd["tarif_pkb_persen"] = float(td["PKB"]["tarif_persen"])
                    if kd.get("tarif_opsen_persen") is None and (td.get("OPSEN_PKB") or {}).get("tarif_persen") is not None:
                        kd["tarif_opsen_persen"] = float(td["OPSEN_PKB"]["tarif_persen"])
                for dl in effective_entities.get("pajak_daerah_lain") or []:
                    jmap = {"BBNKB": "BBNKB", "PBJT": "PBJT", "PAT": "PAT", "MBLB": "MBLB", "REKLAME": "REKLAME"}
                    jk = jmap.get(str(dl.get("jenis", "")).upper())
                    if jk and dl.get("tarif_persen") is None and (td.get(jk) or {}).get("tarif_persen") is not None:
                        dl["tarif_persen"] = float(td[jk]["tarif_persen"])

        kbli_info = None
        wil_nppn_resolved: Optional[str] = None
        nppn_pct_resolved: Optional[float] = None
        norma_pem_pct_resolved: Optional[float] = None
        if effective_props.get("kodeKBLI"):
            kbli_info = self.lookup_kbli(str(effective_props["kodeKBLI"]))
            if kbli_info:
                if wp_kind == "OrangPribadi" and kbli_info.get("terkait_jenis_pekerjaan"):
                    cur_jobs = list(effective_props.get("memilikiPekerjaan") or [])
                    if kbli_info["terkait_jenis_pekerjaan"] not in cur_jobs:
                        cur_jobs.append(kbli_info["terkait_jenis_pekerjaan"])
                    effective_props["memilikiPekerjaan"] = cur_jobs
                ta = kbli_info.get("tax_allowance") or {}
                if wp_kind != "OrangPribadi" and ta.get("eligible_kbli"):
                    if "isBidangUsahaTaxAllowance" not in effective_props:
                        effective_props["isBidangUsahaTaxAllowance"] = True
                    if "isLokasiProvinsiMemenuhiTaxAllowance" not in effective_props:
                        loc_txt = (
                            str(effective_props.get("lokasiProvinsiTaxAllowance") or "")
                            or (perda_info["nama_resmi"] if perda_info else "")
                            or " ".join(effective_props.get("berdomisiliDi") or [] if isinstance(effective_props.get("berdomisiliDi"), list) else [str(effective_props.get("berdomisiliDi") or "")])
                            or ("DKI Jakarta" if effective_props.get("isDomisiliDKI") else "")
                        ).strip()
                        if ta.get("lampiran") == "LAMPIRAN_I":
                            effective_props["isLokasiProvinsiMemenuhiTaxAllowance"] = True
                        elif ta.get("kecuali_dki") and loc_txt:
                            is_dki = ("DKI" in loc_txt.upper()) or ("JAKARTA" in loc_txt.upper())
                            effective_props["isLokasiProvinsiMemenuhiTaxAllowance"] = not is_dki
                        elif ta.get("provinsi_syarat") and loc_txt:
                            provs = [p.strip().upper() for p in ta["provinsi_syarat"].split(",")]
                            loc_up = loc_txt.upper()
                            effective_props["isLokasiProvinsiMemenuhiTaxAllowance"] = any(p in loc_up for p in provs if p)
                pionir = kbli_info.get("industri_pionir") or {}
                if wp_kind != "OrangPribadi" and pionir.get("eligible_kbli") and "isIndustriPionir" not in effective_props:
                    effective_props["isIndustriPionir"] = True
                pk = kbli_info.get("industri_padat_karya") or {}
                if wp_kind != "OrangPribadi" and pk.get("eligible_kbli") and "isIndustriPadatKarya" not in effective_props:
                    loc_txt = (
                        str(effective_props.get("lokasiProvinsiTaxAllowance") or "")
                        or (perda_info["nama_resmi"] if perda_info else "")
                        or " ".join(effective_props.get("berdomisiliDi") or [] if isinstance(effective_props.get("berdomisiliDi"), list) else [str(effective_props.get("berdomisiliDi") or "")])
                        or ("DKI Jakarta" if effective_props.get("isDomisiliDKI") else "")
                    ).strip()
                    effective_props["isIndustriPadatKarya"] = not (
                        pk.get("kecuali_dki") and loc_txt and (("DKI" in loc_txt.upper()) or ("JAKARTA" in loc_txt.upper()))
                    )

                if effective_props.get("hasOmzetTahunan") is not None:
                    wil_raw = effective_props.get("kelompokWilayahNPPN")
                    if not wil_raw:
                        bval = effective_props.get("berdomisiliDi")
                        b_first = bval[0] if isinstance(bval, list) and bval else bval
                        if b_first:
                            wil_raw = _resolve_nppn_wilayah(str(b_first))
                        elif effective_props.get("isDomisiliDKI"):
                            wil_raw = "10_IbuKota_Provinsi"
                        else:
                            wil_raw = "Daerah_Lain"
                    else:
                        wil_raw = _resolve_nppn_wilayah(str(wil_raw))
                    wil_nppn_resolved = wil_raw
                    nppn_pct_resolved = (kbli_info.get("nppn_op") or {}).get(wil_raw)
                    pem_bucket = "nppn_pemeriksaan_op" if wp_kind == "OrangPribadi" else "nppn_pemeriksaan_badan"
                    norma_pem_pct_resolved = (kbli_info.get(pem_bucket) or {}).get(wil_raw)
                    if norma_pem_pct_resolved is not None:
                        effective_props["hasTarifNormaPemeriksaanPersen"] = float(norma_pem_pct_resolved)
                    if (
                        wp_kind == "OrangPribadi"
                        and nppn_pct_resolved is not None
                        and effective_props.get("isPemberitahuanNPPNTepatWaktu") is not False
                        and not effective_entities.get("sumber_penghasilan")
                        and not effective_entities.get("komparasi")
                        and not effective_props.get("isUMKM_PP55")
                        and float(effective_props["hasOmzetTahunan"] or 0.0) <= 4_800_000_000.0
                    ):
                        effective_entities["sumber_penghasilan"] = [{
                            "jenis": "PEKERJAAN_BEBAS",
                            "bruto_tahunan": float(effective_props["hasOmzetTahunan"]),
                            "tarif_nppn_persen": float(nppn_pct_resolved),
                        }]

        ter_hit: Optional[dict] = None
        ter_cat_lookup = self._resolve_ter_kategori_from_props(wp_kind, effective_props)
        bruto_bln = effective_props.get("hasPenghasilanBrutoBulanan")
        if bruto_bln is not None and ter_cat_lookup:
            ter_hit = self.lookup_ter_rate(ter_cat_lookup, float(bruto_bln))
            if ter_hit and "hasTarifTERPersen" not in effective_props:
                effective_props["hasTarifTERPersen"] = float(ter_hit["tarif_persen"])

        # Materialisasi otomatis objek PPh Final tidak-ambigu jika nominal bruto > 0 diisi
        cur_finals = list(effective_props.get("memilikiPenghasilanFinal") or [])
        if (effective_props.get("hasNilaiSewaTanahBangunanTahunan") or 0) > 0 and "Jenis_SewaTanahBangunan" not in cur_finals:
            cur_finals.append("Jenis_SewaTanahBangunan")
        if (
            (effective_props.get("hasBungaDepositoTabunganTahunan") or 0) > 0
            and not any(x in cur_finals for x in ("Jenis_BungaDepositoTabungan", "Jenis_DepositoDHE_USD"))
        ):
            cur_finals.append("Jenis_BungaDepositoTabungan")
        if cur_finals:
            effective_props["memilikiPenghasilanFinal"] = cur_finals

        # Normalisasi berdomisiliDi ke string tunggal agar kompatibel dengan reason_wajib_pajak
        if isinstance(effective_props.get("berdomisiliDi"), list):
            effective_props["berdomisiliDi"] = effective_props["berdomisiliDi"][0] if effective_props["berdomisiliDi"] else None

        cache_key = hashlib.sha1(
            json.dumps(
                {"id": wp_id, "kind": wp_kind, "props": effective_props, "entities": effective_entities},
                sort_keys=True,
                default=str,
            ).encode("utf-8")
        ).hexdigest()
        self._reason_calls += 1
        t_req = time.perf_counter()
        cached = self._cache_get(cache_key)
        if cached is not None:
            cached["cache_hit"] = True
            cached["elapsed_ms"] = round((time.perf_counter() - t_req) * 1000.0, 2)
            self._hit_lat_ms.append(cached["elapsed_ms"])
            return cached

        t0 = time.perf_counter()
        with self._reasoner_lock:
            core_res = reason_wajib_pajak(
                self.paths.reasoning_owl,
                wp_id,
                wp_kind,
                effective_props,
                entities=effective_entities or None,
                return_rdf_graph=True,
            )
            rdf_graph = core_res.pop("_rdf_graph")
            estimasi_pajak = self._estimate_nominal_sparql(
                rdf_graph, wp_id, inferred_classes=core_res["inferred_classes"]
            )
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        # Tambahan metadata lookup non-kalkulasi dari RDF (TER / NPPN KBLI / PBB Perda status)
        inferred_classes = core_res["inferred_classes"]
        if ter_hit is not None:
            ter_cat = next(
                (c.replace("OP_TER_Kategori_", "TER_") for c in inferred_classes if c.startswith("OP_TER_Kategori_")),
                ter_cat_lookup,
            )
            ter_swrl_bln = estimasi_pajak["rincian"].get("pph21_ter_bulanan_idr")
            if ter_swrl_bln is not None:
                estimasi_pajak["rincian"]["pph21_ter_kategori"] = ter_cat
                estimasi_pajak["rincian"]["pph21_ter_persen"] = ter_hit["tarif_persen"]
                estimasi_pajak["rincian"]["pph21_ter_bracket_order"] = ter_hit["bracket_order"]

        fas_ids = {f["id"] for f in core_res.get("fasilitas") or []}
        san_ids = {s["id"] for s in core_res.get("sanksi") or []}
        if kbli_info and effective_props.get("hasOmzetTahunan") is not None and wil_nppn_resolved:
            if (
                "Fasilitas_NPPN_OP_Dibawah_4_8M" in fas_ids
                and effective_props.get("isPemberitahuanNPPNTepatWaktu") is not False
                and nppn_pct_resolved is not None
                and "penghasilan_neto_nppn_idr" in estimasi_pajak["rincian"]
            ):
                estimasi_pajak["rincian"]["nppn_wilayah_kelompok"] = wil_nppn_resolved
                estimasi_pajak["rincian"]["nppn_persen"] = nppn_pct_resolved
            elif "Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5" in san_ids and norma_pem_pct_resolved is not None:
                if "penghasilan_neto_norma_pemeriksaan_idr" in estimasi_pajak["rincian"]:
                    estimasi_pajak["rincian"]["norma_pemeriksaan_wilayah"] = wil_nppn_resolved
                    estimasi_pajak["rincian"]["norma_pemeriksaan_persen"] = norma_pem_pct_resolved

        if pbb_meta:
            for mk, mv in pbb_meta.items():
                estimasi_pajak["rincian"].setdefault(mk, mv)

        elapsed_total = round((time.perf_counter() - t_req) * 1000.0, 2)
        self._miss_lat_ms.append(elapsed_total)
        applied_props = {
            k: v for k, v in effective_props.items()
            if v is not None
        }
        result = {
            "wp_id": wp_id,
            "wp_kind": wp_kind,
            "applied_properties": applied_props,
            "direct_classes": core_res["direct_classes"],
            "inferred_classes": inferred_classes,
            "tarif": core_res["tarif"],
            "fasilitas": core_res["fasilitas"],
            "kewajiban": core_res["kewajiban"],
            "sanksi": core_res["sanksi"],
            "indikasi_risiko": core_res["indikasi_risiko"],
            "computed": core_res["computed"],
            "entities_computed": core_res["entities_computed"],
            "modules_loaded": core_res["modules_loaded"],
            "swrl_stats": core_res["swrl_stats"],
            "kbli_info": kbli_info,
            "perda_info": perda_info,
            "estimasi_pajak": estimasi_pajak,
            "reasoner": "Hybrid OWL 2 SROIQ(D) (HermiT) + W3C SWRL Built-ins + SPARQL SELECT/SKOS/TER/PERDA",
            "elapsed_ms": elapsed_ms,
            "elapsed_total_ms": elapsed_total,
            "cache_hit": False,
        }
        self._cache_put(cache_key, result)
        return result

    def _estimate_nominal_sparql(
        self,
        g: Graph,
        wp_id: str,
        *,
        inferred_classes: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Baca estimasi nominal pajak via SPARQL 1.1 SELECT murni atas triple hasil SWRL (0 SPARQL BIND math)."""
        inf_set = set(inferred_classes or [])
        wp_ref = f"kbr:{wp_id}"
        out: Dict[str, Any] = {
            "metode": "SPARQL 1.1 SELECT atas hasil eksekusi W3C SWRL + HermiT OWL 2 (tanpa kalkulasi BIND/Python)",
            "rincian": {},
        }

        q_swrl = f"""
        PREFIX kbr: <{ONT_BASE_IRI}>
        SELECT ?pphBadanBruto ?pphBadanNet ?save31e ?butBpt
               ?pphUmkm ?porsi500 ?pphOp17 ?terBln ?ter11 ?pph21Dtp
               ?ppnOut ?ppnIn ?ppnNet ?ppnbm
               ?pbbP2 ?pbbP3L ?pkbTot ?bphtbTot ?daerahTot ?potputTot
               ?dendaTot ?bungaKup ?normaPem ?koreksiTot ?susutFiskal ?korSusut ?rugiTot ?pph29Badan ?pph28aBadan ?angs25Badan
        WHERE {{
          BIND({wp_ref} AS ?wp)
          OPTIONAL {{ ?wp kbr:hasilPPhBadanBruto ?pphBadanBruto . }}
          OPTIONAL {{ ?wp kbr:hasilPPhBadanSetelahFasilitas ?pphBadanNet . }}
          OPTIONAL {{ ?wp kbr:hasilPenghematanPasal31E ?save31e . }}
          OPTIONAL {{ ?wp kbr:hasilBranchProfitTax ?butBpt . }}
          OPTIONAL {{ ?wp kbr:hasilPPhFinalUMKM ?pphUmkm . }}
          OPTIONAL {{ ?wp kbr:hasilPorsiBebas500JtOP ?porsi500 . }}
          OPTIONAL {{ ?wp kbr:hasilPPh17Terutang ?pphOp17 . }}
          OPTIONAL {{ ?wp kbr:hasilPPh21TERBulanan ?terBln . }}
          OPTIONAL {{ ?wp kbr:hasilPPh21TER11Bln ?ter11 . }}
          OPTIONAL {{ ?wp kbr:hasilPPh21DTPDitanggungPemerintah ?pph21Dtp . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPPNKeluaran ?ppnOut . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPPNMasukanKreditable ?ppnIn . }}
          OPTIONAL {{ ?wp kbr:hasilPPNKurangBayar ?ppnNet . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPPnBM ?ppnbm . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPBBP2 ?pbbP2 . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPBBP3L ?pbbP3L . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPKBDanOpsen ?pkbTot . }}
          OPTIONAL {{ ?wp kbr:hasilTotalBPHTB ?bphtbTot . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPajakDaerahLain ?daerahTot . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPPhPotput ?potputTot . }}
          OPTIONAL {{ ?wp kbr:hasilDendaAdminSPT ?dendaTot . }}
          OPTIONAL {{ ?wp kbr:hasilTotalSanksiBungaKUP ?bungaKup . }}
          OPTIONAL {{ ?wp kbr:hasilNetoNormaPemeriksaanIDR ?normaPem . }}
          OPTIONAL {{ ?wp kbr:hasilTotalKoreksiFiskal ?koreksiTot . }}
          OPTIONAL {{ ?wp kbr:hasilTotalPenyusutanFiskal ?susutFiskal . }}
          OPTIONAL {{ ?wp kbr:hasilTotalKoreksiPenyusutan ?korSusut . }}
          OPTIONAL {{ ?wp kbr:hasilTotalKompensasiKerugian ?rugiTot . }}
          OPTIONAL {{ ?wp kbr:hasilPPh29KurangBayar ?pph29Badan . }}
          OPTIONAL {{ ?wp kbr:hasilPPh28ALebihBayar ?pph28aBadan . }}
          OPTIONAL {{ ?wp kbr:hasilAngsuranPPh25Bulanan ?angs25Badan . }}
        }}
        LIMIT 1
        """
        for row in g.query(q_swrl):
            is_umkm_badan = "BadanUMKM" in inf_set
            is_umkm_op = "OP_UMKM_Bebas_500Jt" in inf_set or "OP_UMKM_Final_PP55" in inf_set
            if is_umkm_badan and row.pphUmkm is not None:
                out["rincian"]["pph_final_umkm_badan_idr"] = round(float(row.pphUmkm), 2)
            badan_val = row.pphBadanNet if row.pphBadanNet is not None else row.pphBadanBruto
            if badan_val is not None and not is_umkm_badan:
                out["rincian"]["pph_badan_idr"] = round(float(badan_val), 2)
            if row.save31e is not None and "BadanLayakPasal31E" in inf_set:
                out["rincian"]["penghematan_pasal_31e_idr"] = round(float(row.save31e), 2)
            if row.butBpt is not None:
                out["rincian"]["branch_profit_tax_but_idr"] = round(float(row.butBpt), 2)
            if is_umkm_op and row.porsi500 is not None:
                out["rincian"]["porsi_omzet_bebas_500jt_idr"] = round(float(row.porsi500), 2)
            if is_umkm_op and row.pphUmkm is not None:
                out["rincian"]["pph_final_umkm_op_idr"] = round(float(row.pphUmkm), 2)
            if row.pphOp17 is not None:
                out["rincian"]["pph_op_pasal17_idr"] = round(float(row.pphOp17), 2)
            if row.terBln is not None:
                out["rincian"]["pph21_ter_bulanan_idr"] = round(float(row.terBln), 2)
            if row.ter11 is not None:
                out["rincian"]["pph21_ter_11bln_idr"] = round(float(row.ter11), 2)
            if row.pph21Dtp is not None:
                out["rincian"]["pph21_dtp_idr"] = round(float(row.pph21Dtp), 2)
            if row.ppnNet is not None:
                out["rincian"]["ppn_terutang_idr"] = round(float(row.ppnNet), 2)
            elif row.ppnOut is not None:
                out["rincian"]["ppn_terutang_idr"] = round(float(row.ppnOut), 2)
            if row.ppnOut is not None:
                out["rincian"]["ppn_keluaran_idr"] = round(float(row.ppnOut), 2)
            if row.ppnIn is not None and float(row.ppnIn) > 0:
                out["rincian"]["ppn_masukan_kreditable_idr"] = round(float(row.ppnIn), 2)
            if row.ppnbm is not None and float(row.ppnbm) > 0:
                out["rincian"]["ppnbm_terutang_idr"] = round(float(row.ppnbm), 2)
            if row.pbbP2 is not None:
                out["rincian"]["pbb_terutang_idr"] = round(float(row.pbbP2), 2)
            if row.pbbP3L is not None:
                out["rincian"]["pbb_p3l_terutang_idr"] = round(float(row.pbbP3L), 2)
            if row.pkbTot is not None and float(row.pkbTot) > 0:
                out["rincian"]["pkb_dan_opsen_idr"] = round(float(row.pkbTot), 2)
            if row.bphtbTot is not None and float(row.bphtbTot) > 0:
                out["rincian"]["bphtb_terutang_idr"] = round(float(row.bphtbTot), 2)
            if row.daerahTot is not None and float(row.daerahTot) > 0:
                out["rincian"]["pajak_daerah_lain_idr"] = round(float(row.daerahTot), 2)
            if row.potputTot is not None and float(row.potputTot) > 0:
                out["rincian"]["total_pph_potput_idr"] = round(float(row.potputTot), 2)
            if row.dendaTot is not None and float(row.dendaTot) > 0:
                out["rincian"]["denda_administratif_tetap_idr"] = round(float(row.dendaTot), 2)
            if row.bungaKup is not None and float(row.bungaKup) > 0:
                out["rincian"]["sanksi_bunga_kup_idr"] = round(float(row.bungaKup), 2)
            if row.normaPem is not None:
                out["rincian"]["penghasilan_neto_norma_pemeriksaan_idr"] = round(float(row.normaPem), 2)
            if row.koreksiTot is not None:
                out["rincian"]["total_koreksi_fiskal_idr"] = round(float(row.koreksiTot), 2)
            if row.susutFiskal is not None:
                out["rincian"]["total_penyusutan_fiskal_idr"] = round(float(row.susutFiskal), 2)
            if row.korSusut is not None:
                out["rincian"]["total_koreksi_penyusutan_idr"] = round(float(row.korSusut), 2)
            if row.rugiTot is not None:
                out["rincian"]["total_kompensasi_kerugian_idr"] = round(float(row.rugiTot), 2)
            if row.pph29Badan is not None:
                out["rincian"]["pph29_kurang_bayar_badan_idr"] = round(float(row.pph29Badan), 2)
            if row.pph28aBadan is not None:
                out["rincian"]["pph28a_lebih_bayar_badan_idr"] = round(float(row.pph28aBadan), 2)
            if row.angs25Badan is not None:
                out["rincian"]["angsuran_pph25_bulanan_idr"] = round(float(row.angs25Badan), 2)

        # Neto SumberPekerjaanBebas (NPPN) dari SWRL
        q_nppn = f"""
        PREFIX kbr: <{ONT_BASE_IRI}>
        SELECT ?neto WHERE {{
          {wp_ref} kbr:hasSumberPenghasilan ?s .
          ?s a kbr:SumberPekerjaanBebas ;
             kbr:hasilNetoSumber ?neto .
        }}
        LIMIT 1
        """
        for row in g.query(q_nppn):
            out["rincian"]["penghasilan_neto_nppn_idr"] = round(float(row.neto), 2)

        # Rincian PPh Final Pasal 4(2) dari SWRL per transaksi
        q_f42 = f"""
        PREFIX kbr: <{ONT_BASE_IRI}>
        SELECT ?jenis ?tax WHERE {{
          {wp_ref} kbr:hasTransaksiPotput ?t .
          ?t a kbr:TransaksiPPhFinal4_2 ;
             kbr:hasJenisObjekPotput ?jenis ;
             kbr:hasilPPhPotput ?tax .
        }}
        """
        final_parts: List[float] = []
        for row in g.query(q_f42):
            j = str(row.jenis)
            v = round(float(row.tax), 2)
            if j.startswith("SEWA_"):
                out["rincian"]["pph_final_sewa_tanah_bangunan_idr"] = v
            elif j.startswith("DEPOSITO_") or j.startswith("DHE_"):
                out["rincian"]["pph_final_bunga_deposito_idr"] = v
            elif j.startswith("KONSTRUKSI_"):
                out["rincian"]["pph_final_jasa_konstruksi_idr"] = v
            elif j.startswith("PENGALIHAN_"):
                out["rincian"]["pph_final_pengalihan_tanah_bangunan_idr"] = v
            final_parts.append(v)
        if final_parts:
            q_f42_tot = f"""
            PREFIX kbr: <{ONT_BASE_IRI}>
            SELECT (SUM(?tax) AS ?tot) WHERE {{
              {wp_ref} kbr:hasTransaksiPotput ?t .
              ?t a kbr:TransaksiPPhFinal4_2 ;
                 kbr:hasilPPhPotput ?tax .
            }}
            """
            for trow in g.query(q_f42_tot):
                if trow.tot is not None:
                    out["rincian"]["total_pph_final_pasal4_2_idr"] = round(float(trow.tot), 2)

        return out

    def query_provenance(
        self,
        *,
        rule_id: Optional[str] = None,
        document_id: Optional[str] = None,
        domain: Optional[str] = None,
        rule_type: Optional[str] = None,
        quote_contains: Optional[str] = None,
        limit: int = 20,
    ) -> List[dict]:
        """Query SPARQL lokal pada kbr-data.ttl (12.921 aturan)."""
        g = self.get_graph()
        filters = []
        if rule_id:
            safe = rule_id.replace("\\", "\\\\").replace('"', '\\"')
            filters.append(f'FILTER(STR(?ruleId) = "{safe}")')
        if document_id:
            safe = document_id.replace("\\", "\\\\").replace('"', '\\"')
            filters.append(f'FILTER(STR(?docId) = "{safe}")')
        if domain:
            safe = domain.replace("\\", "\\\\").replace('"', '\\"')
            filters.append(f'FILTER(CONTAINS(STR(?domainUri), "{safe}"))')
        if rule_type:
            safe = rule_type.replace("\\", "\\\\").replace('"', '\\"')
            filters.append(f'FILTER(STR(?rtypeUri) = "{BASE_IRI}{safe}")')
        if quote_contains:
            safe = quote_contains.replace("\\", "\\\\").replace('"', '\\"')
            filters.append(f'FILTER(CONTAINS(LCASE(STR(?quote)), LCASE("{safe}")))')

        filter_clause = "\n            ".join(filters)
        safe_limit = max(1, min(int(limit), 200))
        q = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        SELECT ?aturan ?ruleId ?rtypeUri ?docId ?locator ?quote ?status ?domainUri ?mk ?sema
        WHERE {{
            ?aturan rdf:type ?rtypeUri ;
                    kbr:hasRuleId ?ruleId ;
                    kbr:hasSourceLocator ?locator ;
                    kbr:diaturDalam ?reg .
            ?reg kbr:hasDocumentId ?docId .
            OPTIONAL {{ ?aturan kbr:hasSourceQuote ?quote . }}
            OPTIONAL {{ ?aturan kbr:hasStatusValidasi ?status . }}
            OPTIONAL {{ ?aturan kbr:termasukDomain ?domainUri . }}
            OPTIONAL {{ ?aturan kbr:terdampakPutusanMK ?mk . }}
            OPTIONAL {{ ?aturan kbr:merujukSEMA ?sema . }}
            {filter_clause}
        }}
        ORDER BY ?docId ?locator ?ruleId
        LIMIT {safe_limit}
        """
        rows = []
        for r in g.query(q):
            rows.append({
                "aturan_uri": str(r.aturan),
                "rule_id": str(r.ruleId),
                "rule_class": str(r.rtypeUri).split("#")[-1],
                "document_id": str(r.docId),
                "source_locator": str(r.locator),
                "source_quote": str(r.quote) if r.quote is not None else "",
                "validation_status": str(r.status) if r.status is not None else "",
                "domain": str(r.domainUri).split("#")[-1] if r.domainUri is not None else None,
                "mk_ref": str(r.mk).split("#")[-1] if r.mk is not None else None,
                "sema_ref": str(r.sema).split("#")[-1] if r.sema is not None else None,
            })
        return rows

    def sparql_stats(self) -> dict:
        """Ringkasan jumlah aturan per domain & kelas dari graph RDF."""
        g = self.get_graph()
        q_dom = f"""
        PREFIX kbr: <{BASE_IRI}>
        SELECT ?domainUri (COUNT(?a) AS ?cnt)
        WHERE {{
            ?a kbr:hasRuleId ?rid ;
               kbr:termasukDomain ?domainUri .
        }}
        GROUP BY ?domainUri
        ORDER BY DESC(?cnt)
        """
        q_cls = f"""
        PREFIX kbr: <{BASE_IRI}>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        SELECT ?rtypeUri (COUNT(?a) AS ?cnt)
        WHERE {{
            ?a kbr:hasRuleId ?rid ;
               rdf:type ?rtypeUri .
        }}
        GROUP BY ?rtypeUri
        ORDER BY DESC(?cnt)
        """
        by_domain = {str(r.domainUri).split("#")[-1]: int(r.cnt) for r in g.query(q_dom)}
        by_class = {str(r.rtypeUri).split("#")[-1]: int(r.cnt) for r in g.query(q_cls)}
        return {
            "total_triples": len(g),
            "total_rules": sum(by_class.values()),
            "by_domain": by_domain,
            "by_class": by_class,
        }
