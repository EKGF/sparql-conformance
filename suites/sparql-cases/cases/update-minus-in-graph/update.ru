# ?g in MINUS inside GRAPH ?g removes no row, so DELETE deletes them all.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_evalGraph
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_algMinus
# https://www.w3.org/TR/sparql12-update/#deleteInsert
# https://www.w3.org/TR/sparql12-query/#defn_evalGraph
# https://www.w3.org/TR/sparql12-query/#defn_algMinus
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

DELETE { GRAPH ?g { ?s :p ?o } } WHERE { GRAPH ?g { ?s :p ?o MINUS { ?x :q ?g } } }
