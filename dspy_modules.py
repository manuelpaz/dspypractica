import dspy

class TextToSQL(dspy.Signature):
    """Transform natural language questions into SQL queries using the provided database schema context."""
    
    context = dspy.InputField(desc="The database schema information for relevant tables.")
    question = dspy.InputField(desc="The natural language question to answer.")
    sql_query = dspy.OutputField(desc="The SQL query that answers the question.")

class SQLGenerator(dspy.Module):
    def __init__(self):
        super().__init__()
        self.generate_sql = dspy.ChainOfThought(TextToSQL)
    
    def forward(self, context, question):
        return self.generate_sql(context=context, question=question)
