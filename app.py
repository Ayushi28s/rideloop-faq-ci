from fastapi import FastAPI
from pydantic import BaseModel, Field

from faq import answer_question

app = FastAPI(title="RideLoop Rental FAQ", version="1.0.0")


class FaqRequest(BaseModel):
    question: str = Field(min_length=5, max_length=300)


class FaqResponse(BaseModel):
    topic: str
    answer: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/faq", response_model=FaqResponse)
def faq(request: FaqRequest):
    topic, answer = answer_question(request.question)
    return FaqResponse(topic=topic, answer=answer)
