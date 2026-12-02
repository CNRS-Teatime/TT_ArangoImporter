import os
from dotenv import load_dotenv
import thesaurusCreator, thesaurusCleaner, graphCreator, dumpImporter, POPImporter, aioli_cleaner

def main():
    load_dotenv()

    if "THESO_CONFIG" in os.environ:
        thesaurusCreator.create_thesaurus_from_config(os.getenv("THESO_CONFIG"))

    if "DUMP_FOLDER" in os.environ:
        dumpImporter.import_from_dump_main(os.getenv("DB_ADDRESS"), os.getenv("DB_NAME"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"), os.getenv("DUMP_FOLDER"))

    if "POP_DATA_LOCATION" in os.environ:
        POPImporter.insert_and_align_palissy_merimee_joconde_data(os.getenv("POP_DATA_LOCATION"))

    if "GRAPH_CONFIG" in os.environ:
        graphCreator.create_graph_from_config(os.getenv("GRAPH_CONFIG"))

    if "CLEANUP" in os.environ:
        aioli_cleaner.cleanup_aioli(os.getenv("DB_ADDRESS"), os.getenv("DB_NAME"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"))
        thesaurusCleaner.cleanup_database(os.getenv("DB_ADDRESS"), os.getenv("DB_NAME"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"))

    if "COLL_TO_ADD_WEIGHTS_TO" in os.environ:
        for name in os.getenv("COLL_TO_ADD_WEIGHTS_TO").split(","):
            thesaurusCreator.add_weights_with_args(os.getenv("DB_ADDRESS"), os.getenv("DB_NAME"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"), name)


if __name__ == "__main__":
    main()