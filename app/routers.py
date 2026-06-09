from app.agents.agent import AIAgentRouter
from app import prompts
from app.tools.instagram import fetch_raw_instagram_data
from app.tools.streaming import check_platform_availability
from app.schemas import InstaRequest, StreamRequest



# 1. Agent: Insta reader

insta_reader_router = AIAgentRouter(
    name="insta_reader",
    model="claude-3-5-haiku-20241022",
    system_prompt=prompts.INSTA_READER_PROMPT
)

@insta_reader_router.register_tool("fetch_raw_instagram_data", "Fetch web-scraped profile text data from Instagram by username", InstaRequest)
def run_insta_tool(username: str):
    return fetch_raw_instagram_data(username)



# 2. Agent: Interest Profiler

interest_profiler_router = AIAgentRouter(
    name="interest_profiler",
    model="claude-3-5-sonnet-20241022",
    system_prompt=prompts.INTEREST_PROFILER_PROMPT
)

# 3. Agent: Show Matcher

show_matcher_router = AIAgentRouter(
    name="show_matcher",
    model="claude-3-5-sonnet-20241022",
    system_prompt=prompts.SHOW_MATCHER_PROMPT
)


# 4. Agent: Streaming Checker

streaming_checker_router = AIAgentRouter(
    name="streaming_checker",
    model="claude-3-5-haiku-20241022",
    system_prompt=prompts.STREAMING_CHECKER_PROMPT)


@streaming_checker_router.register_tool("check_platform_availability", "Verify which streaming platforms host a specific TV show", StreamRequest)
def run_streaming_tool(show_title: str):
    return check_platform_availability(show_title)