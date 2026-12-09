"""Sources de livres libres de droits : chacune sait chercher et télécharger un EPUB.

Une recherche rend des dictionnaires {source, source_id, titre, auteur} ; `telecharger` rend les octets de l'EPUB.
"""
from . import ebooksgratuits, gutenberg, wikisource

NOMS = {"ebooksgratuits": "Ebooks libres et gratuits", "wikisource": "Wikisource", "gutenberg": "Project Gutenberg"}
MODULES = {"ebooksgratuits": ebooksgratuits, "wikisource": wikisource, "gutenberg": gutenberg}
# Préférée quand plusieurs ont le même livre : relue et mise en page d'abord.
ORDRE = ["ebooksgratuits", "wikisource", "gutenberg"]
