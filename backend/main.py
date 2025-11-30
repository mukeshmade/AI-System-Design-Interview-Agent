from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import design, critique, diagram, compare, followup, save, list, scoring, interview, export_pdf, lld, resume

app.include_router(design.router)
app.include_router(critique.router)
app.include_router(diagram.router)
app.include_router(compare.router)
app.include_router(followup.router)
app.include_router(save.router)
app.include_router(list.router)
app.include_router(scoring.router)
app.include_router(interview.router)
app.include_router(export_pdf.router)
app.include_router(lld.router)
app.include_router(resume.router)
