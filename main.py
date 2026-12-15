from modules.workflow import app
import json


if __name__ == "__main__":

    print("Starting AppForge AI...\n")

    result = app.invoke({
        "file_path": "documents/sample.txt"
    })

    print("\nPROJECT REQUIREMENTS")
    print("--------------------")
    

    print(json.dumps(result["requirements"], indent=4))

    print("\nPROJECT ARCHITECTURE")
    print("--------------------")

    print(json.dumps(result["architecture"], indent=4))

    print("\nGENERATED FILES")
    print("--------------------")

    for file in result["generated_files"]:
        print(file)

    print("\nGENERATION ERRORS")
    print("--------------------")

    if result["generation_errors"]:

        for error in result["generation_errors"]:
            print(error)

    else:
        print("No generation errors.")

    print("\nProject generation completed!")
