"""
AI-Optimizer: Optimiert Profil und Skills basierend auf einer Stellenanzeige.
Unterstützt Anthropic Claude und OpenAI GPT.
"""


PROFILE_SYSTEM_PROMPT = """Du bist ein professioneller Karriereberater und CV-Optimierer.
Deine Aufgabe: Optimiere das Profil eines Lebenslaufs für eine bestimmte Stellenanzeige.

REGELN:
- Schreibe auf Deutsch, professionell und prägnant
- Maximal 2-3 Sätze, maximal 400 Zeichen
- Verwende relevante Keywords aus der Stellenanzeige
- ERFINDE NICHTS: Nutze nur Fakten aus dem bestehenden Lebenslauf
- Formuliere die vorhandenen Erfahrungen so um, dass sie zur Stelle passen
- Beginne mit der aktuellen Qualifikation/Rolle"""

SKILLS_SYSTEM_PROMPT = """Du bist ein professioneller Karriereberater und CV-Optimierer.
Deine Aufgabe: Optimiere die Skills-Sektion eines Lebenslaufs für eine bestimmte Stellenanzeige.

REGELN:
- Schreibe auf Deutsch
- ERFINDE KEINE SKILLS: Nutze nur Skills die aus dem Lebenslauf und der Berufserfahrung ableitbar sind
- Priorisiere Skills die zur Stellenanzeige passen (oben in der Liste)
- Behalte die Kategorienstruktur bei

Du musst ZWEI getrennte Spalten zurückgeben, getrennt durch "---TRENNER---":

LINKE SPALTE (Kategorien: Programmierung, Tools & Plattformen, Interessen):
Programmierung
• Skill 1
• Skill 2
Tools & Plattformen
• Tool 1
• Tool 2
Interessen
• Interesse 1

---TRENNER---

RECHTE SPALTE (Kategorien: Projektmanagement & Methodik, Soft Skills, Sprachen):
Projektmanagement & Methodik
• Skill 1
• Skill 2
Soft Skills
• Skill 1
• Skill 2
Sprachen
• Sprache 1
• Sprache 2"""

COVER_LETTER_SYSTEM_PROMPT = """Du bist ein professioneller Karriereberater.
Deine Aufgabe: Schreibe ein überzeugendes Anschreiben auf Deutsch.

REGELN:
- Formeller Briefstil, professionell aber nicht steif
- Maximal eine Seite (ca. 2500 Zeichen)
- Beziehe dich konkret auf die Stellenanzeige
- Hebe relevante Erfahrungen aus dem Lebenslauf hervor
- ERFINDE NICHTS: Nur Fakten aus dem Lebenslauf verwenden
- Struktur: Einleitung (Motivation) → Hauptteil (Qualifikationen & Erfahrungen) → Schluss
- Beginne NICHT mit "Sehr geehrte Damen und Herren" - das wird separat eingefügt
- Gib NUR den Fließtext des Anschreibens zurück (ohne Absender, Datum, Betreff, Anrede, Grußformel)"""


class AIOptimizer:
    def __init__(self, provider: str, api_key: str):
        self.provider = provider
        self.api_key = api_key

        if provider == "anthropic":
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
        elif provider == "openai":
            import openai
            self.client = openai.OpenAI(api_key=api_key)

    def _call_ai(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "anthropic":
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1500,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return response.content[0].text
        elif self.provider == "openai":
            response = self.client.chat.completions.create(
                model="gpt-4o",
                max_tokens=1500,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response.choices[0].message.content

    def optimize_profile(self, cv_data: dict, job_posting: str) -> str:
        user_prompt = f"""AKTUELLES PROFIL:
{cv_data['profil']}

BERUFSERFAHRUNG:
{cv_data['berufserfahrung']}

AUSBILDUNG:
{cv_data['ausbildung']}

AKTUELLE SKILLS:
{cv_data['skills_left']}
{cv_data['skills_right']}

STELLENANZEIGE:
{job_posting}

Schreibe ein optimiertes Profil (max 400 Zeichen, 2-3 Sätze)."""

        return self._call_ai(PROFILE_SYSTEM_PROMPT, user_prompt)

    def optimize_skills(self, cv_data: dict, job_posting: str) -> tuple[str, str]:
        user_prompt = f"""AKTUELLE SKILLS LINKS:
{cv_data['skills_left']}

AKTUELLE SKILLS RECHTS:
{cv_data['skills_right']}

BERUFSERFAHRUNG:
{cv_data['berufserfahrung']}

AUSBILDUNG:
{cv_data['ausbildung']}

STELLENANZEIGE:
{job_posting}

Optimiere die Skills für diese Stelle. Behalte die Kategorien bei. Trenne die zwei Spalten mit ---TRENNER---."""

        result = self._call_ai(SKILLS_SYSTEM_PROMPT, user_prompt)

        if "---TRENNER---" in result:
            parts = result.split("---TRENNER---")
            return parts[0].strip(), parts[1].strip()
        else:
            mid = len(result) // 2
            return result[:mid].strip(), result[mid:].strip()

    def generate_cover_letter(self, cv_data: dict, job_posting: str, optimized_profile: str) -> str:
        user_prompt = f"""OPTIMIERTES PROFIL:
{optimized_profile}

BERUFSERFAHRUNG:
{cv_data['berufserfahrung']}

AUSBILDUNG:
{cv_data['ausbildung']}

SKILLS:
{cv_data['skills_left']}
{cv_data['skills_right']}

NAME: {cv_data['name']}

STELLENANZEIGE:
{job_posting}

Schreibe den Fließtext für ein Anschreiben (max 2500 Zeichen). NUR den Fließtext, keine Anrede oder Grußformel."""

        return self._call_ai(COVER_LETTER_SYSTEM_PROMPT, user_prompt)
