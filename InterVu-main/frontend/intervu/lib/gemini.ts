import { GoogleGenerativeAI } from "@google/generative-ai";

if (!process.env.GEMINI_API_KEY) {
    console.warn("⚠️ Missing GEMINI_API_KEY in .env.local");
}

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY || "");

interface QuestionParams {
    role: string;
    level: string;
    type: string;
    techstack: string;
    amount: number;
    userid?: string;
}

export async function generateInterviewQuestions(params: QuestionParams) {
    if (!process.env.GEMINI_API_KEY) {
        throw new Error("Missing GEMINI_API_KEY");
    }

    const model = genAI.getGenerativeModel({ model: "gemini-pro" });

    const prompt = `
  Generate ${params.amount} interview questions in JSON format.

  Role: ${params.role}
  Level: ${params.level}
  Interview type: ${params.type} (technical / behavioural / mixed)
  Tech stack: ${params.techstack}
  UserId: ${params.userid || "N/A"}

  Return ONLY valid JSON like this:
  {
    "questions": [
      "Question 1",
      "Question 2"
    ]
  }
  `;

    try {
        const result = await model.generateContent(prompt);
        const response = await result.response;
        let text = response.text();

        // clean any ```json wrapper
        text = text.replace(/```json|```/g, "").trim();

        const parsed = JSON.parse(text);
        return parsed.questions || [];
    } catch (err) {
        console.error("❌ Gemini error:", err);
        throw new Error("Failed to generate interview questions");
    }
}
