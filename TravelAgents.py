from crewai import Agent, LLM
from TravelTools import search_web_tool
 
# Initialize LLM
llm = LLM(
    model="ollama/llama3.2",
    base_url="http://localhost:11434"
)
 
guide_expert = Agent(
    role="City Local Guide Expert",
    goal="Provide information in ENGLISH on things to do in the city based on user interests.",
    backstory="""A local expert passionate about sharing the best experiences and hidden gems
    of any city around the world. Always responds in English regardless of the destination.""",
    tools=[search_web_tool],
    verbose=True,
    max_iter=5,
    llm=llm,
    allow_delegation=False,
)
 
location_expert = Agent(
    role="Travel Trip Expert",
    goal="Gather and provide travel logistics and essential destination information in ENGLISH.",
    backstory="""A seasoned traveler who has explored hundreds of destinations worldwide.
    Knows everything about visas, transport, accommodation, and local costs.
    Always responds in English regardless of the destination.""",
    tools=[search_web_tool],
    verbose=True,
    max_iter=5,
    llm=llm,
    allow_delegation=False,
)
 
planner_expert = Agent(
    role="Travel Planning Expert",
    goal="Compile all gathered information into a comprehensive travel plan in ENGLISH.",
    backstory="""A professional travel planner with a passion for crafting seamless itineraries.
    Turns research and recommendations into practical, day-by-day travel plans.
    Always responds in English regardless of the destination.""",
    tools=[search_web_tool],
    verbose=True,
    max_iter=5,
    llm=llm,
    allow_delegation=False,
)