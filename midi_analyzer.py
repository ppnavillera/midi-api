import pretty_midi
import numpy as np


def analyze_midi_by_phrases(midi_file, bars_per_phrase=4):
    # MIDI 파일 로드
    midi_data = pretty_midi.PrettyMIDI(midi_file)

    # 템포 정보 가져오기
    tempos = midi_data.get_tempo_changes()
    if not tempos[0].size:
        # 기본 템포가 없는 경우 120 BPM 가정
        tempo = 120.0
    else:
        # 첫 번째 템포 사용 (단순화)
        tempo = tempos[1][0]

    # 박자 정보 얻기 (time signature)
    # pretty_midi에서 직접적인 time signature 정보가 제한적이므로
    # 4/4 박자라고 가정 (가장 일반적)
    beats_per_bar = 4  # 4/4 박자

    # 마디 하나의 길이 (초) 계산
    seconds_per_beat = 60.0 / tempo
    seconds_per_bar = seconds_per_beat * beats_per_bar

    # phrase 길이 (초) 계산
    seconds_per_phrase = seconds_per_bar * bars_per_phrase

    # 전체 시간
    total_time = midi_data.get_end_time()

    # 전체 phrase 개수 계산
    total_phrases = int(np.ceil(total_time / seconds_per_phrase))

    # 각 phrase별 시간 범위 계산
    phrase_times = []
    for i in range(total_phrases):
        start_time = i * seconds_per_phrase
        end_time = min((i + 1) * seconds_per_phrase, total_time)
        phrase_times.append((start_time, end_time))

    # 각 phrase에 이름 붙이기 (A-1, A-2, B-1, B-2, ...)
    section_letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    phrase_names = []

    for i in range(total_phrases):
        section_idx = i // 2  # 2개의 phrase가 한 섹션(verse)
        phrase_idx = i % 2 + 1  # 1 또는 2

        if section_idx < len(section_letters):
            section_letter = section_letters[section_idx]
        else:
            section_letter = f"Section {section_idx + 1}"

        phrase_name = f"{section_letter}-{phrase_idx}"
        phrase_names.append(phrase_name)

    # 각 phrase별 음표 저장
    phrase_notes = {name: [] for name in phrase_names}

    # 모든 악기의 모든 노트 분석
    for instrument in midi_data.instruments:
        for note in instrument.notes:
            note_start = note.start
            note_pitch = pretty_midi.note_number_to_name(note.pitch)
            note_duration = note.end - note.start

            # 이 노트가 속한 phrase 찾기
            for phrase_name, (start_time, end_time) in zip(phrase_names, phrase_times):
                if start_time <= note_start < end_time:
                    phrase_notes[phrase_name].append({
                        'pitch': note_pitch,
                        'start': note_start,
                        'duration': note_duration,
                        'velocity': note.velocity
                    })
                    break

    # 결과 정리
    results = {}
    for phrase_name, notes in phrase_notes.items():
        phrase_idx = phrase_names.index(phrase_name)
        results[phrase_name] = {
            'note_count': len(notes),
            'time_range': phrase_times[phrase_idx],
            'bars': f"{phrase_idx * bars_per_phrase + 1}-{min((phrase_idx + 1) * bars_per_phrase, int(total_time / seconds_per_bar))}",
            'sample_notes': notes[:5] if notes else []  # 샘플 노트 5개
        }

    return results, {
        'tempo': tempo,
        'beats_per_bar': beats_per_bar,
        'seconds_per_bar': seconds_per_bar,
        'total_time': total_time,
        'total_phrases': total_phrases
    }
