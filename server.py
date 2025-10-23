from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os
from datetime import datetime
from midi_analyzer import analyze_midi_by_phrases

app = FastAPI(title="MIDI Analyzer API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "MIDI Analyzer API",
        "version": "1.0",
        "endpoints": {
            "analyze": "POST /analyze - Upload MIDI file for analysis"
        }
    }


@app.post("/analyze")
async def analyze_midi(
    file: UploadFile = File(...),
    bars_per_phrase: int = 4
):
    """
    MIDI 파일을 업로드하여 가사 생성에 필요한 음절 수 분석

    Args:
        file: MIDI 파일 (.mid, .midi)
        bars_per_phrase: phrase당 마디 수 (기본값: 4)

    Returns:
        JSON 형식의 분석 결과
    """
    # 파일 확장자 검증
    if not file.filename.endswith(('.mid', '.midi')):
        return JSONResponse(
            status_code=400,
            content={"error": "MIDI 파일만 업로드 가능합니다 (.mid, .midi)"}
        )

    # 임시 파일로 저장
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mid') as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # MIDI 분석 실행
        results, metadata = analyze_midi_by_phrases(tmp_path, bars_per_phrase)

        # 가사 생성용 데이터 구조 생성
        syllable_requirements = {}
        lyrics_constraints = []
        section_summary = {}

        # 섹션별 그룹핑
        section_groups = {}
        for phrase_name, info in results.items():
            if info['note_count'] > 0:
                section_letter = phrase_name.split('-')[0]
                phrase_num = phrase_name.split('-')[1]

                if section_letter not in section_groups:
                    section_groups[section_letter] = []

                section_groups[section_letter].append({
                    'phrase': phrase_name,
                    'syllable_count': info['note_count'],
                    'phrase_number': int(phrase_num),
                    'time_range': info['time_range'],
                    'bars': info['bars']
                })

        # 각 섹션별 요구사항 생성
        for section_letter, phrases in section_groups.items():
            phrases.sort(key=lambda x: x['phrase_number'])

            total_syllables = sum(p['syllable_count'] for p in phrases)
            section_name = f"Verse {section_letter}" if len(phrases) > 1 else f"Section {section_letter}"

            for phrase_info in phrases:
                phrase_key = f"{section_name}-{phrase_info['phrase_number']}"
                syllable_requirements[phrase_key] = phrase_info['syllable_count']

                lyrics_constraints.append({
                    'section': phrase_key,
                    'target_syllables': phrase_info['syllable_count'],
                    'time_range': {
                        'start': round(phrase_info['time_range'][0], 2),
                        'end': round(phrase_info['time_range'][1], 2)
                    },
                    'bars': phrase_info['bars']
                })

            section_summary[section_name] = {
                'total_syllables': total_syllables,
                'phrase_count': len(phrases),
                'phrase_breakdown': {p['phrase']: p['syllable_count'] for p in phrases}
            }

        # 최종 JSON 응답 구조
        response_data = {
            'metadata': {
                'midi_file': file.filename,
                'analysis_date': datetime.now().isoformat(),
                'tempo_bpm': round(metadata['tempo'], 1),
                'time_signature': f"{metadata['beats_per_bar']}/4",
                'total_duration_seconds': round(metadata['total_time'], 2),
                'bars_per_phrase': bars_per_phrase,
                'total_phrases': metadata['total_phrases']
            },
            'syllable_requirements': syllable_requirements,
            'section_summary': section_summary,
            'lyrics_generation_tasks': lyrics_constraints
        }

        return JSONResponse(content=response_data)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"분석 중 오류 발생: {str(e)}"}
        )
    finally:
        # 임시 파일 삭제
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
