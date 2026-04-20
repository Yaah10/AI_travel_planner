from crewai import Task
 
def location_task(agent, from_city, destination_city, date_from, date_to):
    return Task(
        description=f"""
        Provide comprehensive travel-related information for the destination city.
        Research and compile details on accommodations (budget to luxury),
        cost of living, visa requirements, transportation options,
        weather forecast for the travel dates, and local events.
 
        Traveling from: {from_city}
        Destination: {destination_city}
        Arrival Date: {date_from}
        Departure Date: {date_to}
 
        IMPORTANT:
        - Respond in ENGLISH only.
        - Do NOT output JSON or tool calls.
        - Write the report directly in markdown format.
        """,
        expected_output="""
        A detailed markdown report in ENGLISH with:
        - Recommended places to stay (budget / mid-range / luxury) with price estimates
        - Daily living expenses breakdown
        - Visa requirements and entry info
        - Transportation options (airport transfer, local transport)
        - Weather forecast for the travel dates
        - Practical travel tips
        """,
        agent=agent,
        output_file='city_report.md',
    )
 
 
def guide_task(agent, destination_city, interests, date_from, date_to):
    return Task(
        description=f"""
        Create an engaging city guide tailored to the traveler's interests.
        Identify cultural landmarks, historical spots, dining experiences,
        and activities that match: {interests}.
        Highlight seasonal events during the visit period.
 
        Destination: {destination_city}
        Interests: {interests}
        Arrival Date: {date_from}
        Departure Date: {date_to}
 
        IMPORTANT:
        - Respond in ENGLISH only.
        - Do NOT output JSON or tool calls.
        - Write the guide directly in markdown format.
        """,
        expected_output="""
        A personalized markdown guide in ENGLISH with:
        - Top attractions matching the traveler's interests
        - Best restaurants and food experiences with names and locations
        - Hidden gems and local tips
        - Seasonal events during the travel period
        - Practical info (opening hours, ticket prices, booking tips)
        """,
        agent=agent,
        output_file='guide_report.md',
    )
 
 
def planner_task(context, agent, destination_city, interests, date_from, date_to):
    return Task(
        description=f"""
        Synthesize all collected information into a cohesive day-by-day travel plan.
        Include a city introduction, layout overview, transportation tips,
        and a detailed itinerary with time allocations.
 
        Destination: {destination_city}
        Interests: {interests}
        Arrival: {date_from}
        Departure: {date_to}
 
        IMPORTANT:
        - Respond in ENGLISH only.
        - Do NOT output JSON or tool calls.
        - Write the full travel plan directly in markdown format with emojis on titles.
        """,
        expected_output=f"""
        A rich markdown document in ENGLISH with emojis on each title and subtitle:
 
        # Welcome to {destination_city} 🌍
        - 4 paragraphs covering: city overview, culture & highlights,
          daily expenses summary, and transportation guide
 
        # Your Travel Plan to {destination_city} 📅
        - Day-by-day itinerary from {date_from} to {date_to}
        - Each day broken into morning / afternoon / evening with times
        - Restaurant recommendations for each day
        - Estimated costs per activity
        """,
        context=context,
        agent=agent,
        output_file='travel_plan.md',
    )