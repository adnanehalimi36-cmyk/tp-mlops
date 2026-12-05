"""Sert le dossier du projet sur http://127.0.0.1:8080 (page d'accueil : index.html).
Le code et les sorties (.py, .md, .txt, .yaml...) s'affichent dans le navigateur au lieu d'etre telecharges."""
import functools
import http.server
import os

DOSSIER = os.path.dirname(os.path.abspath(__file__))
TEXTE = ['.py', '.md', '.txt', '.log', '.yaml', '.yml', '.json', '.lock', '.dvc', '.ows', '.ps1', '.sh',
         '.csv', '.cmd', '.toml', '.cfg', '.gitignore', '.dockerignore', '']


class Gestionnaire(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        nom = os.path.basename(path)
        ext = os.path.splitext(nom)[1].lower()
        if nom in ('Dockerfile', 'MLproject') or ext in TEXTE:
            return 'text/plain; charset=utf-8'
        return super().guess_type(path)


if __name__ == '__main__':
    print('Site des TP : http://127.0.0.1:8080  (laisser cette fenetre ouverte)')
    http.server.ThreadingHTTPServer(('127.0.0.1', 8080),
                                    functools.partial(Gestionnaire, directory=DOSSIER)).serve_forever()
