def post_to_linkedin(content: str) -> None:
    """Publish a post through an authorised LinkedIn API integration.

    The API integration is deliberately not stubbed as a successful publish.
    Implement OAuth, permission checks, and the authorised publishing API
    before replacing this explicit boundary.
    """
    if not content.strip():
        raise ValueError("Post content must not be empty.")

    raise NotImplementedError(
        "LinkedIn publishing is not configured. The draft was not published."
    )
