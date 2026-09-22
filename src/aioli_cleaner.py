"""
This module contains function to perform customary pre-processing of the aioli_objects
"""
from typing import Iterable

from arango.database import StandardDatabase, StandardCollection
from arango import ArangoClient

AQL_Neighbor_search = "FOR node IN 1..1 ANY @object GRAPH aioli_graph RETURN node"
AQL_Get_Document_of_type = "FOR doc in @@collection FILTER doc.type == @type RETURN doc"
AQL_Remove_from_aioli = "REMOVE @doc IN aioli_objects"
AQL_Remove_project_related_nodes = "FOR doc in aioli_objects FILTER doc['project'] == @key REMOVE doc IN aioli_objects"

def cleanup_projects(db : StandardDatabase, document_coll_name : str = "aioli_objects"):
    """
    Cleanup empty projects in the aioli collection
    RUN THIS LAST, Since projects might be emptied by Layer and Annotation cleanup routines
    :param db:
    :param document_coll_name: Normally should not have to change but you never know
    """
    all_projects : Iterable = db.aql.execute(AQL_Get_Document_of_type, bind_vars={"@collection" : document_coll_name, "type" : "Project"})
    project_to_delete : list[dict] = []

    for project in all_projects:
        results = list(db.aql.execute(AQL_Neighbor_search, bind_vars={"object" : project}))

        if project['heritage'] is None or project['heritage'] == 'none':
            db.aql.execute(AQL_Remove_project_related_nodes, bind_vars={"key" : project["_key"]})
            project_to_delete.append(project)

        elif len(results) < 1: #The project does not have any childrens or an associated heritage object
            project_to_delete.append(project)

    for bad_project in project_to_delete:
        db.aql.execute(AQL_Remove_from_aioli, bind_vars={"doc" : bad_project})

def cleanup_layers(db : StandardDatabase, document_coll_name : str = "aioli_objects"):
    """
    Cleanup empty Layers in the aioli collection
    RUN THIS SECOND, Since layers might be emptied by Annotation cleanup routines
    :param db:
    :param document_coll_name: Normally should not have to change but you never know
    """
    all_layers : Iterable = db.aql.execute(AQL_Get_Document_of_type, bind_vars={"@collection" : document_coll_name, "type" : "Layer"})
    layer_to_delete : list[dict] = []

    for layer in all_layers:
        results = list(db.aql.execute(AQL_Neighbor_search, bind_vars={"object" : layer}))

        if len(results) < 1 : #The layer does not have any childrens ! Mark it for deletion
            layer_to_delete.append(layer)

    for bad_layer in layer_to_delete:
        db.aql.execute(AQL_Remove_from_aioli, bind_vars={"doc": bad_layer})

def cleanup_annotations(db : StandardDatabase, document_coll_name : str = "aioli_objects"):
    all_annotations : Iterable = db.aql.execute(AQL_Get_Document_of_type, bind_vars={"@collection" : document_coll_name, "type" : "Region"})
    annotations_to_delete : list[dict] = []

    for annotation in all_annotations:
        if 'description' not in annotation:
            annotations_to_delete.append(annotation)
        elif not annotation['description']:
            annotations_to_delete.append(annotation)
        else:
            n = 0
            for key in annotation['description']:
                value = annotation['description'][key]
                if isinstance(value, dict):
                    n += 1
                elif not (value == "" or len(value) < 2 or value.isdigit()):
                    n += 1 # We have at least one usable value in the dictionary
            if n == 0:
                annotations_to_delete.append(annotation)

    for bad_annotation in annotations_to_delete:
        db.aql.execute(AQL_Remove_from_aioli, bind_vars={"doc": bad_annotation})

def cleanup_aioli(host: str, db_name: str, user_name: str, password: str):
    """
    Calls the cleanup function in the right order

    :param host: hostname of the arangoDB instance
    :type host: str
    :param db_name: name of the database in which to perform cleanup
    :type db_name: str
    :param user_name: Usename for credentials
    :type user_name: str
    :param password: Password for credentials
    :type password: str
    """

    client : ArangoClient = ArangoClient(hosts=host)
    db : StandardDatabase = client.db(db_name, username=user_name,password=password)

    cleanup_annotations(db)
    cleanup_layers(db)
    cleanup_projects(db)