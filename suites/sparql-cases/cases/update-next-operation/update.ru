# An operation sees what the one before it changed.
# https://www.w3.org/TR/2013/REC-sparql11-update-20130321/#updateLanguage
# https://www.w3.org/TR/sparql12-update/#updateLanguage
PREFIX : <http://example.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { ?s :q ?o } WHERE { ?s :p ?o } ; INSERT { ?s :r ?o } WHERE { ?s :q ?o }
