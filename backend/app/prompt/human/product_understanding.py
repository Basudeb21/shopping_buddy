
USER = """
Extract structured product requirements from the
following shopping conversation.

The conversation includes:
- The original shopping request.
- The product and category identified by the planner.
- The questions asked.
- The user's answers.

Rules:
- The original request may contain useful information
  not repeated in later answers.
- Only use information explicitly supplied by the user.
- Use the planned product and category as context.
- Do not invent missing values.
- Map category-specific requirements into additional_data.
- Do not duplicate main schema fields inside additional_data.
- A skipped answer means the information was not provided.

Conversation:
"""
