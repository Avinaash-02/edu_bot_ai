from services.memory_service import get_checklist_state, update_checklist_state
from services.retrieval_service import get_all_documents

def process_checklist(session_id: str, updates: dict):
    """
    Agent responsible for the guided checklist mode.
    1. Update the state with new answers.
    2. Check which questions are still missing.
    3. If missing, return the next question.
    4. If complete, filter the dataset and return results.
    """
    update_checklist_state(session_id, updates)
    state = get_checklist_state(session_id)

    # Define the questions to ask
    questions = [
        ("name", "What is your Name?"),
        ("preferred_state", f"Nice to meet you, {state.get('name')}! Which State do you prefer for college?"),
        ("stream", "What is your preferred Stream (e.g., BE, BTech)?"),
        ("entrance_exam", "Which Entrance Exam have you taken or plan to take (e.g., TNEA, JEE, GATE)?"),
        ("preferred_branch", "What is your preferred Branch (e.g., Computer Science, Mechanical,Civil)?"),
        ("marks_percentage", "What is your 12th Percentage (e.g., 85%)?"),
        ("category", "What is your Reservation Category (e.g., General, OBC, SC, ST)?"),
    ]

    # Find the first missing question
    for key, q_text in questions:
        if not state.get(key):
            return {"reply": q_text, "is_complete": False, "results": []}

    # If all mandatory fields are filled
    update_checklist_state(session_id, {"completed": True})

    # Filter the dataset
    results = filter_colleges(state)

    if not results:
        reply = "No colleges found based on your criteria."
        return {"reply": reply, "is_complete": True, "results": []}

    reply = f"Thank you, {state['name']}! Based on your preferences, here are the matching colleges:\n\n"
    for r in results:
        reply += f"Here are the Colleges That Match your request\n"
        reply += f"🏫 College Name: {r.get('college_name', 'Unknown')}\n\n"
        reply += f"📍 Location:\nCity: {r.get('city', 'Unknown')}\nState: {r.get('state', 'Unknown')}\n\n"
        reply += f"🎓 Course Details:\nStream: {r.get('stream', 'Unknown')}\nDepartment: {r.get('department', 'Unknown')}\nEntrance Exam: {r.get('entrance_exam', 'Unknown')}\n\n"
        reply += f"📊 Eligibility:\nMinimum % Required: {r.get('minimum_percentage', 'Unknown')}\nReservation: {r.get('reservation', 'Unknown')}\nRank Range: {r.get('rank_range', 'Unknown')}\n\n"
        reply += f"🏨 Facilities:\nHostel: {r.get('hostel', 'Unknown')}\n\n"
        docs = str(r.get('documents', 'None')).split('|')
        reply += f"📄 Required Documents:\n" + "\n".join([f"- {d.strip()}" for d in docs]) + "\n\n"
        reply += f"📅 Application Timeline:\nStart Date: {r.get('start_date', 'Unknown')}\nEnd Date: {r.get('end_date', 'Unknown')}\n\n"
        companies = str(r.get('companies', 'None')).split(',')
        reply += f"💼 Placements:\nTop Recruiters:\n" + "\n".join([f"- {c.strip()}" for c in companies]) + "\n"

    reply += "----------------------------------------\n\n🎯 ELABORATED SUMMARY & NEXT STEPS:\n"

    # Generate dynamic elaboration
    try:
        from config import settings
        from langchain_groq import ChatGroq
        from langchain_core.messages import SystemMessage, HumanMessage
        if settings.GROQ_API_KEY:
            llm = ChatGroq(temperature=0.3, model_name=settings.GROQ_MODEL, groq_api_key=settings.GROQ_API_KEY)
            prompt = f"""
            The user '{state.get('name')}' completed the guided checklist.
            Profile:
            - Stream: {state.get('stream')}
            - Exam: {state.get('entrance_exam')}
            - Branch: {state.get('preferred_branch')}
            - 12th Percentage: {state.get('marks_percentage')}
            - Category: {state.get('category')}

            We found {len(results)} matching colleges.
            Elaborate specifically on the required documents based on their profile.
            For example, explain why they need a Community/Caste Certificate based on their category '{state.get('category')}'.
            Keep it friendly, counselor-like, and concise (3-4 sentences). Do NOT list the colleges again.
            """
            response = llm.invoke([SystemMessage(content="You are a helpful college admission counselor."), HumanMessage(content=prompt)])
            reply += response.content + "\n"
        else:
            reply += "- Best colleges based on marks (filtered to your Percentage in 12th)\n- Gather all your required documents like Mark Sheets and Reservation Certificates.\n"
    except Exception as e:
        reply += "- Gather all your required documents like Mark Sheets and Reservation Certificates.\n"

    return {"reply": reply, "is_complete": True, "results": results}

def filter_colleges(state: dict):
    """
    Strictly filters the dataset based on all 7 preferences.
    To avoid hallucination, we only return matches from Chroma DB metadata or content.
    Since chunking.py hasn't saved all fields to metadata yet, we might need to parse.
    Actually, let's extract it safely.
    """
    data = get_all_documents()
    docs = data.get('documents', [])
    metadatas = data.get('metadatas', [])

    filtered_results = []

    try:
        req_pct = float(str(state.get('marks_percentage', '0')).replace('%', '').strip())
    except ValueError:
        req_pct = 0.0

    for doc_content, meta in zip(docs, metadatas):
        # We need to extract all fields since they might not be in metadata.
        # But we will use what's in metadata and doc_content
        content_lower = doc_content.lower()

        # 1. State match
        if state['preferred_state'].lower() not in content_lower:
            continue

        # 2. Stream match
        if state['stream'].lower() not in content_lower:
            continue

        # 3. Entrance exam match
        if state['entrance_exam'].lower() not in content_lower:
            continue

        # 4. Branch match
        if state['preferred_branch'].lower() not in content_lower:
            continue

        # 5. Category match
        if state['category'].lower() not in content_lower and 'general' not in content_lower:
             continue

        # 6. Percentage check (rough extraction from text if not in metadata)
        try:
            col_pct_str = meta.get('minimum_percentage', '0')
            col_pct = float(str(col_pct_str).replace('%', '').strip())
            if req_pct < col_pct:
                continue
        except ValueError:
            pass

        # We parse the full details from the document string since it holds the rich text
        # Format in chunking.py: "College Name: X. Location: City, State. Stream: S in Dept. Entrance Exam Required: E. 12th Percentage Required: P. Hostel Facilities: H. Documents Required: D. Application Dates: from S to E. Reservation Category: R. Rank Range (Cutoff): C. Placement Companies: C."

        import re
        def extract(pattern, text):
            match = re.search(pattern, text)
            return match.group(1).strip() if match else "Unknown"

        filtered_results.append({
            "college_name": extract(r"College Name: (.*?)\.", doc_content),
            "city": extract(r"Location: (.*?),", doc_content),
            "state": extract(r"Location: .*?, (.*?)\.", doc_content),
            "stream": extract(r"Stream: (.*?) in", doc_content),
            "department": extract(r"Stream: .*? in (.*?)\.", doc_content),
            "entrance_exam": extract(r"Entrance Exam Required: (.*?)\.", doc_content),
            "minimum_percentage": extract(r"12th Percentage Required: (.*?)\.", doc_content),
            "hostel": extract(r"Hostel Facilities: (.*?)\.", doc_content),
            "documents": extract(r"Documents Required: (.*?)\.", doc_content),
            "start_date": extract(r"Application Dates: from (.*?) to", doc_content),
            "end_date": extract(r"Application Dates: from .*? to (.*?)\.", doc_content),
            "reservation": extract(r"Reservation Category: (.*?)\.", doc_content),
            "rank_range": extract(r"Rank Range \(Cutoff\): (.*?)\.", doc_content),
            "companies": extract(r"Placement Companies: (.*?)\.", doc_content),
        })

        # Limit to top 5 results
        if len(filtered_results) >= 10:
            break

    return filtered_results
