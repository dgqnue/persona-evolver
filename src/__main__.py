"""
Persona Evolver CLI 入口

运行方式：
    python -m persona_evolver.cli show <agent_id>
    python -m persona_evolver.cli radar <agent_id>
    python -m persona_evolver.cli history <agent_id>
"""

from .cli import main

if __name__ == "__main__":
    main()
