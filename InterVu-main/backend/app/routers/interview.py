from fastapi import APIRouter, Depends, HTTPException
from typing import List
from datetime import datetime
from bson import ObjectId

from ..models.interview import InterviewInDB, InterviewCreate, InterviewResponse
from ..db.mongo import interviews_col
from ..routers.auth import get_current_user  # ✅ fixed import

router = APIRouter(prefix="/interview", tags=["interviews"])


# ✅ Save an interview
@router.post("/save", response_model=InterviewResponse)
async def save_interview(interview: InterviewCreate, current=Depends(get_current_user)):
    doc = InterviewInDB(
        user_id=str(current["id"]),
        questions=interview.questions,
        answers=interview.answers,
        role=interview.role,
        level=interview.level,
        type=interview.type,
        techstack=interview.techstack,
        created_at=datetime.utcnow()
    )

    result = await interviews_col().insert_one(doc.dict(by_alias=True))
    saved = await interviews_col().find_one({"_id": result.inserted_id})

    # 🔑 Fix: cast ObjectId to string
    if saved and "_id" in saved:
        saved["_id"] = str(saved["_id"])

    return InterviewResponse(**saved)


# ✅ Get all past interviews
@router.get("/history", response_model=List[InterviewResponse])
async def get_history(current=Depends(get_current_user)):
    cursor = interviews_col().find({"user_id": str(current["id"])})
    results = await cursor.to_list(length=100)

    # 🔑 Fix each document’s ObjectId
    for doc in results:
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])

    return [InterviewResponse(**doc) for doc in results]


# ✅ Get single interview by ID
@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(interview_id: str, current=Depends(get_current_user)):
    if not ObjectId.is_valid(interview_id):
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    interview = await interviews_col().find_one({
        "_id": ObjectId(interview_id),
        "user_id": str(current["id"]),
    })

    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    # 🔑 Fix ObjectId before returning
    interview["_id"] = str(interview["_id"])

    return InterviewResponse(**interview)

# ✅ Delete interview by ID
@router.delete("/{interview_id}")
async def delete_interview(interview_id: str, current=Depends(get_current_user)):
    if not ObjectId.is_valid(interview_id):
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    result = await interviews_col().delete_one({
        "_id": ObjectId(interview_id),
        "user_id": str(current["id"]),
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Interview not found")

    return {"message": "Interview deleted successfully"}


# ✅ Evaluate interview answers
@router.post("/{interview_id}/evaluate")
async def evaluate_interview(interview_id: str, current=Depends(get_current_user)):
    """
    Evaluate answers in a completed interview and provide feedback.
    """
    from ..agents import evaluate_full_interview, generate_coaching
    from ..db.mongo import user_profiles_col
    
    if not ObjectId.is_valid(interview_id):
        raise HTTPException(status_code=400, detail="Invalid interview ID")
    
    # Get interview
    interview = await interviews_col().find_one({
        "_id": ObjectId(interview_id),
        "user_id": str(current["id"])
    })
    
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    questions = interview.get("questions", [])
    answers = interview.get("answers", [])
    role = interview.get("role", "")
    level = interview.get("level", "Junior")
    
    # Evaluate all answers
    evaluation = await evaluate_full_interview(questions, answers, role, level)
    
    # Get historical weaknesses
    profile = await user_profiles_col().find_one({"user_id": str(current["id"])})
    historical_weaknesses = profile.get("weaknesses", []) if profile else []
    
    # Generate coaching
    coaching = await generate_coaching(evaluation, historical_weaknesses)
    
    # Update interview with evaluation
    await interviews_col().update_one(
        {"_id": ObjectId(interview_id)},
        {"$set": {
            "evaluations": evaluation["evaluations"],
            "overall_score": evaluation["overall_score"],
            "feedback": coaching["summary_feedback"],
            "strengths": evaluation["strengths"],
            "weaknesses": evaluation["weaknesses"]
        }}
    )
    
    # Update user profile with new strengths/weaknesses
    if profile:
        # Merge with existing
        all_strengths = list(set(profile.get("strengths", []) + evaluation["strengths"]))
        all_weaknesses = list(set(profile.get("weaknesses", []) + evaluation["weaknesses"]))
        
        await user_profiles_col().update_one(
            {"user_id": str(current["id"])},
            {"$set": {
                "strengths": all_strengths[:10],  # Keep top 10
                "weaknesses": all_weaknesses[:10]
            }}
        )
    
    return {
        "evaluation": evaluation,
        "coaching": coaching
    }
