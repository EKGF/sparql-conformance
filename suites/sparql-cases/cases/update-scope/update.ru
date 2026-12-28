# A group in WHERE of an update doesn't see the variables around it.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#defn_evalJoin
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#func-bound
# https://www.w3.org/TR/sparql12-update/#deleteInsert
# https://www.w3.org/TR/sparql12-query/#defn_evalJoin
# https://www.w3.org/TR/sparql12-query/#func-bound
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { :x :bound ?z } WHERE { :x :q ?v . { BIND(BOUND(?v) AS ?z) } }
