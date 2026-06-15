from web.runner import build_prompt


def test_prompt_includes_topic_and_pipeline_instruction():
    prompt = build_prompt("בינה מלאכותית בחינוך")
    assert "בינה מלאכותית בחינוך" in prompt
    # must instruct Reuven to run the full pipeline end to end
    assert "חן" in prompt and "יעל" in prompt and "יובל" in prompt and "גיא" in prompt
