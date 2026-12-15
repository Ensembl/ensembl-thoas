import pytest
from ariadne import graphql

from graphql_service.ariadne_app import prepare_executable_schema
from graphql_service.tests.test_db_client import FakeMongoDbClient


@pytest.mark.asyncio
@pytest.mark.parametrize("basic", [False, True])
@pytest.mark.parametrize("primary", [False, True])
async def test_transcript_gencode_metadata(basic, primary):
    client = FakeMongoDbClient()
    metadata = {}
    if basic:
        metadata["gencode_basic"] = {"label": "GENCODE basic"}
    if primary:
        metadata["gencode_primary"] = {
            "value": "GENCODE primary",
            "label": "GENCODE primary",
            "definition": "Primary transcript definition",
            "description": "",
        }
    client.mongo_db["transcript"].insert_one(
        {
            "type": "Transcript",
            "genome_id": "genome",
            "stable_id": "ENST00000380152.7",
            "metadata": metadata,
        }
    )
    query = """
    {
      transcript(by_id: {genome_id: "genome", stable_id: "ENST00000380152.7"}) {
        metadata {
          gencode_basic { label }
          gencode_primary { value label definition description }
        }
      }
    }
    """
    success, result = await graphql(
        prepare_executable_schema(),
        {"query": query},
        context_value={"mongo_db_client": client},
    )
    assert success
    assert "errors" not in result
    assert result["data"]["transcript"]["metadata"] == {
        "gencode_basic": metadata.get("gencode_basic"),
        "gencode_primary": metadata.get("gencode_primary"),
    }
