
import json
from pathlib import Path
import xml.etree.ElementTree as ET


from modules.ai_analyzer import generate_with_retry


def generate_code_file(file_path, requirements, architecture, output_dir):

    prompt = f"""
    You are an expert Java Spring Boot developer and Maven build engineer.

    Generate the complete content for the requested project file.

    The requested file may be:
    1. A Java source file (.java)
    2. A Maven configuration file (pom.xml)
    3. An application configuration file (application.properties)

    For pom.xml:
    - Use Spring Boot 3.2.3.
    - Use Java 17.
    - Include Spring Web, Spring Data JPA and Spring Security.
    - Include MySQL Connector/J.
    - Include Lombok.
    - Include JJWT dependencies: jjwt-api, jjwt-impl and jjwt-jackson.
    - Include Spring Boot testing dependencies.
    - Include the Spring Boot Maven plugin.

    For Java files:
    - Follow Java and Spring Boot best practices.
    - Include necessary package declarations and imports.
        PROJECT REQUIREMENTS:
        {json.dumps(requirements, indent=2)}

        PROJECT ARCHITECTURE:
        {json.dumps(architecture, indent=2)}

        FILE TO GENERATE:
        {file_path}

    Instructions:
    1. Generate complete and functional code.
    2. Follow Java and Spring Boot best practices.
    3. Use the architecture and requirements provided.
    4. Include necessary package declarations and imports.
    5. Do not include explanations or Markdown code fences.

    Return valid JSON in this format:
    {{
        "path": "{file_path}",
        "content": "complete source code here"
    }}
    """

    print(f"Generating: {file_path}")

    response = generate_with_retry(prompt)

    result = json.loads(response.text)


    # Validate generated response
    if not isinstance(result, dict):
        raise ValueError("Invalid response from AI.")

    if result.get("path") != file_path:
        raise ValueError("Generated file path does not match requested path.")

    content = result.get("content")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Generated file content is empty.")

    # Basic Java code validation
    if file_path.endswith(".java"):

        java_declarations = [
            "class ",
            "interface ",
            "enum ",
            "record "
        ]

        if not any(declaration in content for declaration in java_declarations):
            raise ValueError(f"Invalid Java file: {file_path}")



    # Validate XML files
    if file_path.endswith(".xml"):

        try:
            ET.fromstring(content)

        except ET.ParseError as error:
            raise ValueError(
                f"Invalid XML file: {file_path}"
            ) from error



    # Validate application.properties
    if file_path.endswith(".properties"):

        for line_number, line in enumerate(content.splitlines(), start=1):

            line = line.strip()

            # Ignore blank lines and comments
            if not line or line.startswith("#") or line.startswith("!"):
                continue

            # Every property must contain '=' or ':'
            if "=" not in line and ":" not in line:
                raise ValueError(
                    f"Invalid property at line {line_number}: {line}"
                )



    relative_path = Path(file_path)

    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError("Invalid file path.")

    output_root = Path(output_dir).resolve()
    target_path = (output_root / relative_path).resolve()

    if not target_path.is_relative_to(output_root):
        raise ValueError("File path is outside the project directory.")

    # Create directories and save the generated code
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(result["content"], encoding="utf-8")

    print(f"Saved: {target_path}")

    return str(target_path)
