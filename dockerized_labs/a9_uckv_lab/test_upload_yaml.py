import io
import unittest

from app import app


class YamlUploadTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def upload(self, document):
        return self.client.post(
            "/upload_yaml", data={"file": (io.BytesIO(document), "sample.yaml")}
        )

    def test_upload_renders_standard_yaml(self):
        response = self.upload(b"title: ordinary document\n")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"ordinary document", response.data)

    def test_malformed_yaml_redirects_with_generic_error(self):
        response = self.upload(b"title: [unfinished")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/lab1")
        with self.client.session_transaction() as session:
            self.assertEqual(
                session["_flashes"],
                [("message", "The uploaded file is not valid YAML.")],
            )
