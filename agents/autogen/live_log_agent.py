from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_help import saveAutogenResponse
from types import SimpleNamespace



class LiveLogAgent(AssistantAgent):
	def __init__(self, name:str, model_client:OpenAIChatCompletionClient, system_message:str, tools:list, live_log_file:str = None, rewrite_livelog_on_run:bool = True):
		self.live_log_file = live_log_file
		self.rewrite_livelog_on_run = rewrite_livelog_on_run
		self.last_message_text = ""
		if live_log_file and rewrite_livelog_on_run:
			with open(live_log_file, 'w', encoding = "UTF-8") as f:
				f.write("")
				f.close()
		# Вызываем конструктор родительского класса
		super().__init__(
			name = name,
			system_message = system_message,
			model_client = model_client,
			tools = tools
		)
	
			
	async def on_messages_stream(
		self,
		messages,
		cancellation_token
	):
		"""Process messages and stream the response.

		Args:
			messages: Sequence of messages to process
			cancellation_token: Token for cancelling operation

		Yields:
			Events, messages and final response during processing
		"""
		print(f"Событие on_messages_stream в {self.name}\n")
		if self.live_log_file != None:
			pseudo_response = SimpleNamespace()
			pseudo_response.messages = messages
			saveAutogenResponse(self.live_log_file, pseudo_response, 'a')
			
		# вызов родительского генератора
		async for event in super().on_messages_stream(messages, cancellation_token):
			yield event
		
