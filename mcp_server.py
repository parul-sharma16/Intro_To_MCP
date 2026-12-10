from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# TODO: Write a tool to read a doc
@mcp.tool(
    name="read_doc_content",
    description="Read the contents of the document and return it as a string."    
)

def read_document(doc_id: str=Field(description="ID of the document to read")):
    if doc_id not in docs:
        raise ValueError(f"Doc with doc id {doc_id} not found")
    return docs[doc_id]

# TODO: Write a tool to edit a doc
@mcp.tool(
    name="edit_doc",
    description="Edit a document by replacing a string in the document with a new string."
)

def edit_document(
    doc_id:str=Field(description="ID of the document to edit"),
    old_str:str=Field(description="The text to replace. Must match exactly, including whitespaces."),
    new_str:str=Field(description="New text.")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with doc id {doc_id} not found")
    docs[doc_id]=docs[doc_id].replace(old_str,new_str)
    

# TODO: Write a resource to return all doc id's
# This is a direct resource
@mcp.resource(
    "docs://documents",
    mime_type="application/json" 
    # mime_type is a hint to the client, who's eventually going to ask for this resource, that we're going to send back a string that contains some structured json data.
    # so it's up to the client to deserialize that data, or turn it into some usable data structure.
)
def list_docs()->list[str]:
    return list(docs.keys())
    # python SDK automatically turns whatever we're going to return, into a string.
    
# TODO: Write a resource to return the contents of a particular doc
# This is a templated resource
@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"    
)
def fetch_doc(doc_id:str)->str:
    if doc_id not in docs:
        raise ValueError(f"Doc with doc id {doc_id} not found")
    return docs[doc_id]

# TODO: Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in markdown format"
)
def format_document(
    doc_id:str=Field(description="ID of the document to format")
)->list[base.Message]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.

    The id of the document you need to reformat is:
    <document_id>
    {doc_id}
    </document_id>

    Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
    Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
    """
    return [base.UserMessage(prompt)]
    
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
