import os
import sys
import anthropic
import argparse
from app.agents.orchestrator import AIOrchestrator
from app.routers import insta_reader_router, interest_profiler_router, show_matcher_router, streaming_checker_router
from dotenv import load_dotenv



def run_pipeline(username: str):
    load_dotenv()
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise Exception("Error: Environment variable ANTHROPIC_API_KEY  is not set in environment or .env file.")


    client = anthropic.Anthropic(api_key=api_key)
    orchestrator = AIOrchestrator(client=client)


    orchestrator.include_agent(insta_reader_router)
    orchestrator.include_agent(interest_profiler_router)
    orchestrator.include_agent(show_matcher_router)
    orchestrator.include_agent(streaming_checker_router)

    print(f"\n Starting Date Night Orchestrator Pipeline for user: {username}")
    print("--------------------------------------------------")

    try:
        # Step 1: Reading Instagram (Haiku)
        print("\n[Step 1/4] Extracting data via InstaReader (Haiku)...")
        raw_data = orchestrator.run_agent(
            "insta_reader",
            f"Fetch and structure raw data for profile: {username}"
        )

        # Step 2: Analyze Interests (Sonnet)
        print("\n[Step 2/4] Analyzing psychological profile via InterestProfiler (Sonnet)...")
        profile = orchestrator.run_agent(
            "interest_profiler",
            f"Analyze this raw text output and generate a psychographic profile: {raw_data}"
        )

        # Step 3: Match TV series (Sonnet)
        print("\n[Step 3/4] Curation of tailored TV shows via ShowMatcher (Sonnet)...")
        shows = orchestrator.run_agent(
            "show_matcher",
            f"Generate exactly 3 TV show recommendations based on this psychographic data: {profile}"
        )

        # Step 4: Check Streaming (Haiku)
        print("\n[Step 4/4] Auditing platforms via StreamChecker (Haiku)...")
        final_report = orchestrator.run_agent(
            "streaming_checker",
            f"Filter and check availability on Netflix and HBO for the following recommendations:\n{shows}"
        )

        print("\n================ FINAL DATE PLAN ================\n")
        print(final_report)
        print("\n============================================================")
    except Exception as e:
        raise Exception(f"\nPipeline failed with error: {str(e)}")

if __name__ == "__main__":

    if len(sys.argv) > 1:
        target_username = sys.argv[1]
    else:
        target_username = "@clara_detective"

    run_pipeline(target_username)