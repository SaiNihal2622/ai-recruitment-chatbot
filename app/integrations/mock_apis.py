def schedule_interview(candidate_name: str, email: str, time: str):
    """
    Mock function to simulate scheduling an interview.
    In a real app, this would use Google Calendar API or Calendly.
    """
    return {
        "status": "success",
        "message": f"Interview scheduled for {candidate_name} at {time}. Invite sent to {email}."
    }

def notify_hr(candidate_email: str, role: str):
    """
    Mock function to simulate sending an email notification to HR.
    """
    return {
        "status": "success",
        "message": f"HR notified about new candidate {candidate_email} for {role}."
    }
