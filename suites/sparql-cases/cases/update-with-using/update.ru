# USING takes the place of WITH for WHERE, and WITH still names the graph for the template.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/sparql12-update/#deleteInsert
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

WITH :g1 INSERT { ?s :q ?o } USING :g2 WHERE { ?s :p ?o }
