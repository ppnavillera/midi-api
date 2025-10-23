# MIDI Analyzer API

MIDI 파일을 분석하여 가사 생성에 필요한 음절 수를 반환하는 REST API 서버

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python server.py
```

또는

```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

## API 엔드포인트

### GET /
API 정보 확인

### POST /analyze
MIDI 파일 업로드 및 분석

**Parameters:**
- `file`: MIDI 파일 (.mid, .midi)
- `bars_per_phrase`: phrase당 마디 수 (기본값: 4)

**Example:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@your_song.mid" \
  -F "bars_per_phrase=4"
```

### GET /health
서버 상태 확인

## 응답 예시

```json
{
  "metadata": {
    "midi_file": "song.mid",
    "tempo_bpm": 120.0,
    "time_signature": "4/4",
    "total_duration_seconds": 180.5,
    "bars_per_phrase": 4,
    "total_phrases": 8
  },
  "syllable_requirements": {
    "Verse A-1": 32,
    "Verse A-2": 28
  },
  "section_summary": {
    "Verse A": {
      "total_syllables": 60,
      "phrase_count": 2
    }
  },
  "lyrics_generation_tasks": [...]
}
```
