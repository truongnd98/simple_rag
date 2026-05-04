class LLMProvider:
    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        raise NotImplementedError
