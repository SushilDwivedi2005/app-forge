from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from modules.document_reader import read_document
from modules.ai_analyzer import analyze_requirements
from modules.architecture_planner import plan_architecture
from modules.code_generator import generate_code_file

# Define workflow state
class AppState(TypedDict, total=False):
    file_path: str
    document_text: str
    requirements: dict
    architecture:dict
    generated_files: list[str]
    generation_errors: list[str]


# Node 1: Read document
def document_reader_node(state: AppState):

    print("Reading document...")

    text = read_document(state["file_path"])

    return {
        "document_text": text
    }


# Node 2: Analyze requirements
def requirement_analyzer_node(state: AppState):

    print("Analyzing requirements...")

    result = analyze_requirements(state["document_text"])

    return {
        "requirements": result.model_dump()
    }

# Node 3: Architecture Planner
def architecture_planner_node(state: AppState):

    print("Planning project architecture...")

    architecture = plan_architecture(state["requirements"])

    return {
        "architecture": architecture
    }


# Node 4: Generate code
def code_generator_node(state: AppState):

    print("Generating project code...\n")

    output_dir = "generated_apps/employee-management-system"

    generated_files = []
    generation_errors = []

    for file_path in state["architecture"]["backend_structure"]:

        try:
            generated_file = generate_code_file(
                file_path=file_path,
                requirements=state["requirements"],
                architecture=state["architecture"],
                output_dir=output_dir
            )

            generated_files.append(generated_file)

        except Exception as error:

            message = f"{file_path}: {error}"

            generation_errors.append(message)

            print(f"Failed to generate {file_path}: {error}")

    return {
        "generated_files": generated_files,
        "generation_errors": generation_errors
    }




# Build workflow
workflow = StateGraph(AppState)

workflow.add_node("document_reader", document_reader_node)
workflow.add_node("requirement_analyzer", requirement_analyzer_node)
workflow.add_node("architecture_planner", architecture_planner_node)
workflow.add_node("code_generator", code_generator_node)

workflow.add_edge(START, "document_reader")
workflow.add_edge("document_reader", "requirement_analyzer")
workflow.add_edge("requirement_analyzer", "architecture_planner")
workflow.add_edge("architecture_planner", "code_generator")
workflow.add_edge("code_generator", END)


app = workflow.compile()



