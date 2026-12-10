"""An instance folder: node.csv, link.csv (GMNS-style, with cost and travel_time), settings.yml, manifest.yml,
reference/book.json (the numbers the book prints, used by verify)."""
import csv
import json
import os


def _yml(path):
    out = {}
    for line in open(path):
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1); v = v.strip()
            try:
                out[k.strip()] = int(v)
            except ValueError:
                try:
                    out[k.strip()] = float(v)
                except ValueError:
                    out[k.strip()] = v
    return out


class Instance:
    def __init__(self, folder):
        self.folder = folder
        self.name = os.path.basename(folder.rstrip("/"))
        self.settings = _yml(os.path.join(folder, "settings.yml"))
        self.manifest = _yml(os.path.join(folder, "manifest.yml"))
        self.arcs = {}
        for r in csv.DictReader(open(os.path.join(folder, "link.csv"))):
            self.arcs[(int(r["from_node_id"]), int(r["to_node_id"]))] = (float(r["cost"]), float(r["travel_time"]))
        self.nodes = [int(r["node_id"]) for r in csv.DictReader(open(os.path.join(folder, "node.csv")))]
        ref = os.path.join(folder, "reference", "book.json")
        self.book = json.load(open(ref)) if os.path.exists(ref) else {}
        self.o, self.d = self.settings["origin"], self.settings["destination"]
        self.T = self.settings["time_limit"]
