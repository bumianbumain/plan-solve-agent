from PlanAndSolveAgent import PlanAndSolveAgent
from Client import HelloAgentsLLM

agent = PlanAndSolveAgent(HelloAgentsLLM())
agent.run("帮我查一下今天北京的天气，并推荐一套穿搭。")
