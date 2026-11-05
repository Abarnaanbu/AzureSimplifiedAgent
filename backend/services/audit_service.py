from db.connection import SessionLocal
from db.models import Conversation
from db.models import Execution


def log_conversation(
    user_id,
    prompt,
    response
):

    db = SessionLocal()

    try:

        row = Conversation(
            user_id=user_id,
            prompt=prompt,
            response=response
        )

        db.add(row)

        db.commit()

    finally:

        db.close()


def log_execution(
    command,
    status,
    stdout,
    stderr
):

    db = SessionLocal()

    try:

        row = Execution(
            command=command,
            status=status,
            stdout=stdout,
            stderr=stderr
        )

        db.add(row)

        db.commit()

    finally:

        db.close()