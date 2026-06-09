import os
import sys
import anthropic
import argparse
from app.agents.orchestrator import AIOrchestrator
from app.routers import insta_reader_router, interest_profiler_router, show_matcher_router, streaming_checker_router
from dotenv import load_dotenv



def run_pipeline(username: str):
    load_dotenv()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise Exception("Error: Environment variable ANTHROPIC_API_KEY  is not set in environment or .env file.")
    else:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    client = anthropic.Anthropic(api_key=api_key)
    orchestrator = AIOrchestrator(client=client)


    orchestrator.include_agent(insta_reader_router)
    orchestrator.include_agent(interest_profiler_router)
    orchestrator.include_agent(show_matcher_router)
    orchestrator.include_agent(streaming_checker_router)

    print(f"\n Starting Date Night Orchestrator Pipeline for user: {username}")
    print("--------------------------------------------------")

    try:
        final_report = orchestrator.run_pipeline(
            main_user_prompt=f"Execute the full date night preparation workflow for Instagram profile: {username}. Provide the final verified show recommendations available on my active subscriptions (Netflix/HBO)."
        )

        print("\n================ FINAL DATE PLAN ================\n")
        print(final_report)
        print("\n============================================================")

        input("Press ENTER to exit...")
    except Exception as e:
        raise Exception(f"\nPipeline failed with error: {str(e)}")


def main():
    parser = argparse.ArgumentParser(
        description="AI Agent Orchestrator: Friday Date Night Planner based on Claude API."
    )

    parser.add_argument(
        "-username",
        type=str,
        default="@marina_detective",
        help="Instagram username of the person (e.g., @marina_detective, @alice_cyber, @julia) (default: @marina_detective)"
    )

    args = parser.parse_args()
    run_pipeline(args.username)



if __name__ == "__main__":
    main()