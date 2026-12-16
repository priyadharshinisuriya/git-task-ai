from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field
from transformers import pipeline

app = FastAPI(title="Ticket classifier")

# loaded once, when the server starts
classifier = pipeline("text-classification", model="ticket_model")


class TicketIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(min_length=1)  # empty or blank text returns 422


@app.post("/predict")
def predict(ticket: TicketIn):
    result = classifier(ticket.text, truncation=True)[0]
    return {"label": result["label"], "confidence": round(result["score"], 4)}
