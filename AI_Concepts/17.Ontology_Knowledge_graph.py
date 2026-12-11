'''

1.What is Ontology?

    Ontology is a formal definition of the concepts, entities, properties, and relationships within a particular domain.


In simple terms, it defines the rules and structure of knowledge.


Image a Nike product domain.

An ontology might define:
    product
    Brand
    Category
    Supplier
    Customer

And define relationships such as:
    Product belongs to Category
    Product is manufactured by Supplier
    Product belongs to Brand.


Think of Ontology as a blueprint or schema that defines how knowledge should be structured.


------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


2.What is a Knowledge Graph?


    A knowledge Graph is a structured representation of entities and their relationships.


It stores actual entities and connections between them.


Example: Nike Product Knowledge Graph


            Nike Air Max (Product)  ---- Belongs to ---->  Footwear (category)


            Nike Air Max ---- MADE_BY ----> Nike (Brand)


            Nike Air Max ---- SUITABLE_FOR ----> Running (Use case)

------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------      


3. Ontology vs Knowledge Graph



Ontology                                Knowledge Graph

Defines the structure                   Stores actual Knowledge

Defines concepts and rules              Contains entities and relationships

Acts like a blueprint                   Acts like a connected knowledge network

Defines what relationships mean         Contains actual relationship instances



------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------



User Query  ->  Ontology    -> Knowledge Graph  -> LLM/AI Agent

'''