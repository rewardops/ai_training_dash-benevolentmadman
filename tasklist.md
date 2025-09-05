* **Task 1 (Spike): Research, Plan, & Validate MCP Toolchain**
  * **What to Build:** Before any code is written, you must establish a foundation of knowledge and a robust architectural plan.
  * **How to Build (The Workflow):**
    1. **Research (Learn):** Use the AI agent to learn about the core technologies. Ask it to explain how MCP works, summarize the documentation for the MCP Toolbox for Databases, and describe the mcp-ui specification for generating frontend elements.
    2. **Plan (Collaborative Refinement):** Direct the AI to create a comprehensive architectural plan for the entire application, including sequence diagrams and API contracts. Critically review and refine this plan.
    3. **Explore (Validate):** Direct the AI to help you configure the MCP Toolbox in your IDE. Then, run a manual end-to-end test of the data flow within the IDE's chat interface to validate your configuration and assumptions before proceeding.
  * **How to Build (The Workflow):** Use IDE Agent Explain and QA capabilities or Gemini/ChatGPT/Grok or other chats to learn new concepts. Post questions in slack. Apply the "The "Plan First" Mandate & Collaborative Refinement" and “IDE-Based Exploration & Configuration Validation” patterns. By the end of this task you should have clarity on
    * the business objectives of the hackathon
    * the key components of the PCO that you will need to build to fulfill the business objectives.
    * the details of the tech stack that will be used.
      * *Database Toolbox Docs: [**Database Toolbox Docs**](https://googleapis.github.io/genai-toolbox/)*
      * *LLM-Sandbox Docs: [**Llm-toolbox Docks**](https://github.com/vndee/llm-sandbox) **& [code-sandbox-mcp docs](https://github.com/philschmid/code-sandbox-mcp/tree/main)***
      * *MCP-UI Specification: [**MCP-UI Docs**](https://github.com/idosal/mcp-ui) **& [MCP-UI POC](https://github.com/iamadi11/mcp-ui-poc)***
* **Task 2 (Dev): Create Failing Test Suite & Skeletons**
  * **What to Build:** You will direct the AI to generate complete, but initially failing, test suites for both the backend (pytest) and the frontend (jest with React Testing Library). These tests will codify the architectural plan you created. You will then have the AI write the minimal FastAPI and React skeleton code required to make these initial tests pass.
  * **How to Build (The Workflow):** Apply the "TDD & Implementation" patterns. This entire task is about setting up your contract with the AI.
* **Task 3 (Dev): Implement Backend ReAct Agent**
  * **What to Build:** This is the core of the backend. You will manage the AI to build out the full ReAct agent logic within the FastAPI service. This involves integrating the MCP clients and implementing the core orchestration graph (e.g., using LangGraph) that turns a user's question into a UI resource.
  * **How to Build (The Workflow):** This is a larger component. Apply the full fractal workflow: Plan the agent's internal logic, Explore options, TDD the agent's decision-making, Implement, and write the necessary build scripts (Makefile or run.sh).
* **Task 4 (Dev): Implement Frontend Chat Interface**
  * **What to Build:** You will manage the AI to build and test the React component for the chatbot UI, ensuring it handles websocket communication and can render the UI resources (Markdown, Chart.js code, etc.) sent from the backend.
  * **How to Build (The Workflow):** Apply the full fractal workflow to this frontend component.
* **Task 5 (DevOps): Create Documentation and Deployment Scripts**
  * **What to Build:** You will direct the AI to write end-to-end tests (e.g., using Playwright), update the README.md with setup instructions, and generate all necessary Docker and docker-compose files for easy deployment.
  * **How to Build (The Workflow):** Apply the "Finalization" pattern from the tutorial.
