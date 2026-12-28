"""Reglas de seguridad del compose. python3 -m unittest discover tests  (necesita Docker Compose; no arranca nada)"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(shutil.which("docker"), "hace falta docker compose")
class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = subprocess.run(["docker", "compose", "--env-file", ".env.example", "config", "--format", "json"], cwd=ROOT, capture_output=True, text=True, check=True)
        cls.data = json.loads(out.stdout)
        cls.services = cls.data["services"]

    def nets(self, name):
        s = self.services[name]
        if s.get("network_mode", "").startswith("service:"):
            return self.nets(s["network_mode"].split(":")[1])
        return set(s["networks"])

    def sees(self, a):
        return {b for b in self.services if b != a and self.nets(a) & self.nets(b)}

    def test_ningun_contenedor_puede_ganar_privilegios(self):
        for name, s in self.services.items():
            self.assertIn("no-new-privileges:true", s.get("security_opt", []), name)
            self.assertFalse(s.get("privileged"), name)

    def test_los_puertos_se_publican_solo_en_ipv4(self):
        for name, s in self.services.items():
            for p in s.get("ports", []):
                self.assertEqual(p.get("host_ip"), "0.0.0.0", f"{name}:{p['published']}")

    def test_solo_el_panel_y_watchtower_controlan_docker_y_nadie_mas_los_ve(self):
        control = {n for n, s in self.services.items() if any(v["source"].endswith("docker.sock") for v in s.get("volumes", []))}
        self.assertEqual(control, {"control-panel", "watchtower"})
        for name in control:
            self.assertEqual(self.sees(name), control - {name})

    def test_el_navegador_de_paginas_ajenas_no_tiene_salida_ni_ve_a_los_demas(self):
        self.assertEqual(self.sees("flaresolverr"), {"prowlarr", "gluetun", "qbittorrent"})
        for n in self.nets("flaresolverr"):
            net = self.data["networks"][n]
            self.assertTrue(net.get("internal"), n)
            self.assertEqual(net["driver_opts"]["com.docker.network.bridge.gateway_mode_ipv4"], "isolated")

    def test_otros_proyectos_solo_ven_la_vpn(self):
        self.assertEqual({n for n in self.services if "salida" in self.nets(n)}, {"gluetun", "qbittorrent"})
        self.assertEqual(self.data["networks"]["salida"]["name"], "media-salida")


if __name__ == "__main__":
    unittest.main()
