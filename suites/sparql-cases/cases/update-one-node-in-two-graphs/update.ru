# A blank node that WHERE finds is the same node in the graph that gets it.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#def_datasetPattern
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#deleteInsert
# https://www.w3.org/TR/sparql12-update/#def_datasetPattern
# https://www.w3.org/TR/sparql12-update/#deleteInsert
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { GRAPH :g1 { ?s ?p ?o } } WHERE { ?s ?p ?o }
