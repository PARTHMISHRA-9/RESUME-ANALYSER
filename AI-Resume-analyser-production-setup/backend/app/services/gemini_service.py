import json
import re
import google.generativeai as genai

from app.config import Config
from app.services.ats_engine import extract_keywords


class GeminiService:
    def __init__(self):
        self.enabled = bool(Config.GEMINI_API_KEY)
        if self.enabled:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(Config.GEMINI_MODEL)

    def build_recommendations(self, resume_text, job_description, ats_result):
        if not self.enabled:
            return self._local_recommendations(resume_text, job_description, ats_result)

        prompt = f"""
Return strict JSON only with keys:
improvements, missingSkills, projectSuggestions, interviewPreparation, careerAdvice.
Each value must be an array of concise professional strings.

Resume:
{resume_text[:12000]}

Job description:
{(job_description or "")[:6000]}

ATS result:
{json.dumps(ats_result)}
"""
        try:
            response = self.model.generate_content(prompt)
            return self._parse_json(response.text)
        except Exception:
            return self._local_recommendations(resume_text, job_description, ats_result)

    def _parse_json(self, text):
        cleaned = text.strip()
        cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.S)
            if not match:
                raise ValueError("Gemini returned an invalid JSON response")
            data = json.loads(match.group(0))

        required = ["improvements", "missingSkills", "projectSuggestions", "interviewPreparation", "careerAdvice"]
        return {key: data.get(key, []) if isinstance(data.get(key, []), list) else [str(data.get(key))] for key in required}

    def _local_recommendations(self, resume_text, job_description, ats_result):
        missing = ats_result.get("keywordAnalysis", {}).get("missing", [])[:8]
        keywords = extract_keywords(job_description or resume_text, 10)
        return {
            "improvements": [
                item["suggestion"] for item in ats_result.get("recommendations", [])
            ] or ["Use clearer sections, measurable bullet points, and role-specific keywords."],
            "missingSkills": missing,
            "projectSuggestions": [
                f"Build a project that demonstrates {keyword} with measurable outcomes."
                for keyword in keywords[:4]
            ],
            "interviewPreparation": [
                "Prepare STAR stories for your strongest projects and quantified achievements.",
                "Review questions around the top skills requested in the job description.",
            ],
            "careerAdvice": [
                "Tailor the resume summary and skills section for each target role.",
                "Prioritize recent, measurable achievements over broad responsibility lists.",
            ],
        }
