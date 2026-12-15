import json

from modules.ai_analyzer import generate_with_retry


def plan_architecture(requirements):

    prompt = f"""
    You are a senior software architect.

    Based on the following project requirements,
    create a detailed software architecture plan.

    Requirements:
    {json.dumps(requirements, indent=4)}

    Return valid JSON with these fields:

    {{
        "project_name": "Project name",
        "architecture_style": "Architecture type",
        # "backend_structure": [
        #     "pom.xml",
        #     "src/main/java/com/ems/EmployeeManagementApplication.java",
        #     "src/main/resources/application.properties"
        # ],


        "backend_structure": [
        "pom.xml",
        "src/main/java/com/ems/EmployeeManagementApplication.java",
        "src/main/java/com/ems/controller/AuthController.java",
        "src/main/java/com/ems/controller/EmployeeController.java",
        "src/main/java/com/ems/service/AuthService.java",
        "src/main/java/com/ems/service/EmployeeService.java",
        "src/main/java/com/ems/repository/EmployeeRepository.java",
        "src/main/java/com/ems/model/Employee.java",
        "src/main/java/com/ems/security/JwtTokenProvider.java",
        "src/main/java/com/ems/security/SecurityConfig.java",
        "src/main/resources/application.properties"
        ],

        "frontend_structure": [
            "folder and file paths"
        ],
        "database_entities": [
            "entity names"
        ],
        "development_steps": [
            "implementation steps"
        ]
    }}

    Rules:
    1. Follow the specified technologies.
    2. Keep the architecture suitable for the project size.
    3. Avoid unnecessary complexity.
    4. Return JSON only.
    """

    response = generate_with_retry(prompt)

    return json.loads(response.text)