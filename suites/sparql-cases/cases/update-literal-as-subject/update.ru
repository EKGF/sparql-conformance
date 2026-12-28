# INSERT leaves out a triple with a literal as subject.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#insert
# https://www.w3.org/TR/sparql12-update/#insert
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { ?o :of ?s } WHERE { ?s :p ?o }
