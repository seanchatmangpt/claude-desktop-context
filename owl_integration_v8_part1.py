                'reasoning_type': 'RDFS',
                'initial_triples': initial_size,
                'final_triples': final_size,
                'inferred_triples': final_size - initial_size,
                'graph': graph
            }
        
        elif reasoning_type == 'custom':
            # Custom reasoning with SPARQL CONSTRUCT rules
            custom_rules = config.get('custom_rules', [])
            result = self._apply_custom_reasoning(graph, custom_rules)
        
        else:
            raise ValueError(f"Unsupported reasoning_type: {reasoning_type}")
        
        # Extract inferred facts
        result['inferred_facts'] = self._extract_inferred_facts(graph, config)
        
        return result
    
    def _apply_custom_reasoning(self, graph, rules):
        """Apply custom reasoning rules using SPARQL CONSTRUCT"""
        initial_size = len(graph)
        inferred_count = 0
        
        for rule in rules:
            if rule.get('type') == 'sparql_construct':
                query_str = rule.get('query')
                if query_str:
                    try:
                        # Execute CONSTRUCT query
                        result_graph = graph.query(query_str)
                        
                        # Add inferred triples
                        for triple in result_graph:
                            if triple not in graph:
                                graph.add(triple)
                                inferred_count += 1
                    
                    except Exception as e:
                        logger.warning(f"Failed to execute custom rule: {e}")
        
        return {
            'reasoning_type': 'Custom',
            'initial_triples': initial_size,
            'final_triples': len(graph),
            'inferred_triples': inferred_count,
            'graph': graph
        }
    
    def _extract_inferred_facts(self, graph, config):
        """Extract meaningful inferred facts from reasoning results"""
        extraction_query = config.get('fact_extraction_query')
        
        if extraction_query:
            # Use custom SPARQL query to extract facts
            facts = []
            for row in graph.query(extraction_query):
                fact = {f"var_{i}": str(val) for i, val in enumerate(row)}
                facts.append(fact)
            return facts
        
        else:
            # Default extraction - find new class memberships
            class_query = """
            SELECT DISTINCT ?instance ?class WHERE {
                ?instance a ?class .
                FILTER(?class != <http://www.w3.org/2002/07/owl#NamedIndividual>)
                FILTER(?class != <http://www.w3.org/2002/07/owl#Thing>)
            }
            """
            
            facts = []
            for row in graph.query(class_query):
                facts.append({
                    'instance': str(row.instance),
                    'type': str(row.class),
                    'fact_type': 'class_membership'
                })
            
            return facts
    
    def _execute_sparql_queries(self, graph, queries):
        """Execute SPARQL queries against reasoning results"""
        results = {}
        
        for query_name, query_config in queries.items():
            query_str = query_config.get('query')
            query_type = query_config.get('type', 'SELECT')
            
            if not query_str:
                continue
            
            try:
                if query_type == 'SELECT':
                    query_results = []
                    for row in graph.query(query_str):
                        result_row = {}
                        for var_name in row.labels:
                            result_row[var_name] = str(row[var_name])
                        query_results.append(result_row)
                    
                    results[query_name] = {
                        'type': 'SELECT',
                        'results': query_results,
                        'count': len(query_results)
                    }
                
                elif query_type == 'ASK':
                    ask_result = bool(graph.query(query_str))
                    results[query_name] = {
                        'type': 'ASK',
                        'result': ask_result
                    }
                
                elif query_type == 'CONSTRUCT':
                    construct_graph = graph.query(query_str)
                    results[query_name] = {
                        'type': 'CONSTRUCT',
                        'triples': len(construct_graph),
                        'graph': construct_graph.serialize(format='turtle')
                    }
            
            except Exception as e:
                logger.error(f"Failed to execute query '{query_name}': {e}")
                results[query_name] = {'error': str(e)}
        
        return results
    
    def _validate_reasoning_results(self, result, config):
        """Validate reasoning results against expected outcomes"""
        expected = config['expected_inferences']
        
        # Check minimum inferred triples
        if 'min_inferred_triples' in expected:
            if result['inferred_triples'] < expected['min_inferred_triples']:
                raise ValueError(
                    f"Expected at least {expected['min_inferred_triples']} inferred triples, "
                    f"got {result['inferred_triples']}"
                )
        
        # Check specific facts
        if 'required_facts' in expected:
            graph = result['graph']
            for fact in expected['required_facts']:
                if fact['type'] == 'class_membership':
                    subject = URIRef(fact['subject'])
                    obj = URIRef(fact['object'])
                    if (subject, RDF.type, obj) not in graph:
                        raise ValueError(f"Expected fact not found: {subject} a {obj}")
        
        # Check query results
        if 'query_expectations' in expected and 'query_results' in result:
            for query_name, expectation in expected['query_expectations'].items():
                if query_name in result['query_results']:
                    query_result = result['query_results'][query_name]
                    if 'min_results' in expectation:
                        if query_result.get('count', 0) < expectation['min_results']:
                            raise ValueError(
                                f"Query '{query_name}' returned {query_result.get('count', 0)} results, "
                                f"expected at least {expectation['min_results']}"
                            )
    
    def _query_sparql_endpoint(self, endpoint, query):
        """Query external SPARQL endpoint"""
        # Implementation would use SPARQLWrapper or similar
        # For now, return empty graph
        return Graph()

class OWLOntologyTask(ServiceTask):
    """Service task for ontology management and manipulation"""
    
    def _run(self, my_task):
        """Execute ontology operations"""
        extensions = getattr(self, 'extensions', {})
        
        if 'owl_ontology' in extensions:
            config = extensions['owl_ontology']
            operation = config.get('operation', 'load')
            
            if operation == 'load':
                result = self._load_ontology(config)
            elif operation == 'merge':
                result = self._merge_ontologies(my_task, config)
            elif operation == 'validate':
                result = self._validate_ontology(my_task, config)
            elif operation == 'extract':
                result = self._extract_ontology_info(my_task, config)
            else:
                raise ValueError(f"Unknown ontology operation: {operation}")
            
            # Set result
            result_var = config.get('result_variable', 'ontology_result')
            my_task.set_data(**{result_var: result})
        
        return super()._run(my_task)
    
    def _load_ontology(self, config):
        """Load ontology from various sources"""
        source = config.get('source', 'file')
        
        if source == 'file':
            file_path = config.get('file_path')
            graph = Graph()
            graph.parse(file_path, format=config.get('format', 'xml'))
            
            return {
                'operation': 'load',
                'source': source,
                'triples': len(graph),
                'graph': graph
            }
        
        elif source == 'url':
            url = config.get('url')
            graph = Graph()
            graph.parse(url, format=config.get('format', 'xml'))
            
            return {
                'operation': 'load',
                'source': source,
                'url': url,
                'triples': len(graph),
                'graph': graph
            }
        
        else:
            raise ValueError(f"Unsupported ontology source: {source}")
    
    def _merge_ontologies(self, my_task, config):
        """Merge multiple ontologies"""
        ontology_vars = config.get('ontology_variables', [])
        merged_graph = Graph()
        
        source_info = []
        for var in ontology_vars:
            ontology_data = my_task.get_data(var)
            if isinstance(ontology_data, dict) and 'graph' in ontology_data:
                source_graph = ontology_data['graph']
                for triple in source_graph:
                    merged_graph.add(triple)
                source_info.append({
                    'variable': var,
                    'triples': len(source_graph)
                })
        
        return {
            'operation': 'merge',
            'sources': source_info,
            'merged_triples': len(merged_graph),
            'graph': merged_graph
        }
    
    def _validate_ontology(self, my_task, config):
        """Validate ontology consistency"""
        ontology_var = config.get('ontology_variable', 'ontology_result')
        ontology_data = my_task.get_data(ontology_var)
        
        if not isinstance(ontology_data, dict) or 'graph' not in ontology_data:
            raise ValueError(f"Invalid ontology data in variable '{ontology_var}'")
        
        graph = ontology_data['graph']
        
        # Basic validation checks
        validation_results = {
            'operation': 'validate',
            'total_triples': len(graph),
            'checks': {}
        }
        
        # Check for OWL consistency patterns
        validation_results['checks']['owl_classes'] = len(list(graph.subjects(RDF.type, OWL.Class)))
        validation_results['checks']['owl_properties'] = len(list(graph.subjects(RDF.type, OWL.ObjectProperty))) + \
                                                        len(list(graph.subjects(RDF.type, OWL.DatatypeProperty)))
        validation_results['checks']['individuals'] = len(list(graph.subjects(RDF.type, OWL.NamedIndividual)))
        
        # Check for obvious inconsistencies
        inconsistencies = []
        
        # Example: Check for classes that are both equivalent and disjoint
        equiv_query = """
        SELECT ?c1 ?c2 WHERE {
            ?c1 owl:equivalentClass ?c2 .
            ?c1 owl:disjointWith ?c2 .
        }
        """
        
        for row in graph.query(equiv_query):
            inconsistencies.append(f"Class {row.c1} is both equivalent and disjoint with {row.c2}")
        
        validation_results['inconsistencies'] = inconsistencies
        validation_results['consistent'] = len(inconsistencies) == 0
        
        return validation_results
    
    def _extract_ontology_info(self, my_task, config):
        """Extract structural information from ontology"""
        ontology_var = config.get('ontology_variable', 'ontology_result')
        ontology_data = my_task.get_data(ontology_var)
        
        if not isinstance(ontology_data, dict) or 'graph' not in ontology_data:
            raise ValueError(f"Invalid ontology data in variable '{ontology_var}'")
        
        graph = ontology_data['graph']
        
        # Extract ontology structure
        structure = {
            'operation': 'extract',
            'classes': [],
            'properties': [],
            'individuals': [],
            'hierarchy': {}
        }
        
        # Extract classes
        for cls in graph.subjects(RDF.type, OWL.Class):
            class_info = {'uri': str(cls)}
            
            # Get label
            for label in graph.objects(cls, RDFS.label):
                class_info['label'] = str(label)
                break
            
            # Get comment
            for comment in graph.objects(cls, RDFS.comment):
                class_info['comment'] = str(comment)
                break
            
            # Get superclasses
            superclasses = []
            for super_cls in graph.objects(cls, RDFS.subClassOf):
                if super_cls != OWL.Thing:
                    superclasses.append(str(super_cls))
            class_info['superclasses'] = superclasses
            
            structure['classes'].append(class_info)
        
        # Extract properties
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            prop_info = {
                'uri': str(prop),
                'type': 'ObjectProperty'
            }
            
            # Get domain and range
            for domain in graph.objects(prop, RDFS.domain):
                prop_info['domain'] = str(domain)
                break
            
            for range_cls in graph.objects(prop, RDFS.range):
                prop_info['range'] = str(range_cls)
                break
            
            structure['properties'].append(prop_info)
        
        for prop in graph.subjects(RDF.type, OWL.DatatypeProperty):
            prop_info = {
                'uri': str(prop),
                'type': 'DatatypeProperty'
            }
            
            # Get domain and range
            for domain in graph.objects(prop, RDFS.domain):
                prop_info['domain'] = str(domain)
                break
            
            for range_type in graph.objects(prop, RDFS.range):
                prop_info['range'] = str(range_type)
                break
            
            structure['properties'].append(prop_info)
        
        return structure

print("✅ OWL Integration for CDCS v8.0 - Part 1 loaded")
print("   - OWLReasoningTask: Service task for OWL reasoning")
print("   - OWLOntologyTask: Ontology management operations")
print("   - Full semantic inference pipeline with SPARQL support")
