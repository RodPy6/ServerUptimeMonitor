from sendblue_api import SendblueAPI
from exceptions import OopsMyFaultError, APIError
from config import SEND_FROM_NUMBER, SEND_TO_NUMBER, SENDBLUE_API_KEY, SENDBLUE_API_SECRET


CLIENT = SendblueAPI(
    api_key=SENDBLUE_API_KEY,
    api_secret=SENDBLUE_API_SECRET,
)


def send_service_is_down(service: str):
    response = CLIENT.messages.send(
        content=f"Service {service} is down!🔔🆘",
        from_number=SEND_FROM_NUMBER,
        number=SEND_TO_NUMBER,
    )
    STATUS = response.status
    if STATUS == "ERROR":
        raise APIError(f"API request to SendBlue failed with status code: {STATUS}")
    return True

def send_service_is_up_again(service: str):
    response = CLIENT.messages.send(
        content=f"Service {service} is live again!🎉🎉",
        from_number=SEND_FROM_NUMBER,
        number=SEND_TO_NUMBER,
    )
    STATUS = response.status
    if STATUS == "ERROR":
        raise APIError(f"API request to SendBlue failed with status code: {STATUS}")
    return True


def send_failure_notification(problem: str):
    if problem == "uptime monitor":
        content = "Errors keep raising. There was nothing the system could do to handle them."

    elif problem == "database":
        content = "Database is not working."

    elif problem == "developer":
        content = "It seems that you have made a mistake in the code. Check the logs to find the problem."

    else:
        raise OopsMyFaultError("Wrong problem passed to send_failure_notification(problem: str)")

    response = CLIENT.messages.send(
        content=content,
        from_number=SEND_FROM_NUMBER,
        number=SEND_TO_NUMBER,
    )
    STATUS = response.status
    if STATUS == "ERROR":
        raise APIError(f"API request to SendBlue failed with status code: {STATUS}")
    return True

