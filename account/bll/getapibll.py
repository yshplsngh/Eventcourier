"""Business logic for GET (read) endpoints of the account app."""


def get_me_bll(user):
    """The profile fields the frontend may see. Never includes the Google account id."""
    return {"id": user.pk, "email": user.email, "name": user.name}
