# GRAPH ?g with a subquery in WHERE counts for each graph.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_evalGraph
# https://www.w3.org/TR/sparql12-update/#deleteInsert
# https://www.w3.org/TR/sparql12-query/#defn_evalGraph
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { ?g :size ?n } WHERE { GRAPH ?g { SELECT (COUNT(*) AS ?n) { ?s :p ?o } } }
