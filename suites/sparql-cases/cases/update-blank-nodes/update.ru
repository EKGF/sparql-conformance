# A blank node in INSERT is a new one for each row.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#insert
# https://www.w3.org/TR/2013/REC-sparql11-query-20130321/#templatesWithBNodes
# https://www.w3.org/TR/sparql12-update/#insert
# https://www.w3.org/TR/sparql12-query/#templatesWithBNodes
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { ?s :has _:n . _:n :value ?o } WHERE { ?s :p ?o }
