
from groq_service import generate_answer


def test_groq_connection():
    question = "What is a security deposit?"
    context = """
    The tenant must pay a security deposit of Rs. 20,000
    before occupying the property. The deposit is refundable
    after the tenancy ends, subject to deductions for damages.
    """

    try:
        answer = generate_answer(question, context)

        print("\nGROQ CONNECTION SUCCESSFUL!")
        print("\nGenerated Answer:")
        print(answer)

    except Exception as error:
        print("\nGROQ CONNECTION FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    test_groq_connection()
