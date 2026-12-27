from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from models.schemas import EmailRequest, EmailResponse
from utils.guardrails import InvalidEmail, TokenBudgetExceeded


app = FastAPI(title="AI Customer Email Assistant")


# Avoid returning the submitted email in validation errors.
@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "Provide sender_name, subject and body as non-empty strings in JSON."},
    )


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post(
    "/api/v1/emails/process",
    response_model=EmailResponse,
    responses={
        413: {"description": "Request exceeds the token budget"},
        422: {"description": "Missing or invalid email fields"},
        502: {"description": "Invalid structured response from Gemini"},
        503: {"description": "Gemini unavailable or not configured"},
        504: {"description": "Gemini request timed out"},
    },
)
def process_customer_email(email: EmailRequest) -> EmailResponse:
    try:
        # Load Gemini only for valid email requests so health checks stay independent.
        from workflows.execution import process_email

        return process_email(email.model_dump())
    except InvalidEmail as error:
        raise HTTPException(422, str(error)) from None
    except TokenBudgetExceeded as error:
        raise HTTPException(413, str(error)) from None
    except TimeoutError:
        raise HTTPException(504, "Gemini timed out. Please try again later.") from None
    except ValueError:
        raise HTTPException(502, "Gemini returned an invalid structured response.") from None
    except RuntimeError:
        raise HTTPException(503, "Gemini is unavailable. Check configuration or try again later.") from None
