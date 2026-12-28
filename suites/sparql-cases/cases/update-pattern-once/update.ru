# WHERE is evaluated once, before something changes.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/sparql12-update/#deleteInsert
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

DELETE { ?s :p ?o } INSERT { ?s :p ?n } WHERE { ?s :p ?o BIND(?o + 1 AS ?n) }
