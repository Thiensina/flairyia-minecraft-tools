import io
import unittest
from unittest.mock import Mock
from catalog import CurseForgeCatalog


class CatalogTests(unittest.TestCase):
    def test_missing_key_is_rejected(self):
        with self.assertRaises(ValueError): CurseForgeCatalog("")

    def test_exact_version_and_loader_are_required_before_network(self):
        opener=Mock();client=CurseForgeCatalog("unit-test-value",opener=opener)
        with self.assertRaises(ValueError): client.search("exploration",minecraft_version="latest",loader="forge")
        opener.open.assert_not_called()

    def test_metadata_request_and_cache(self):
        response=Mock();response.__enter__=Mock(return_value=io.BytesIO(b'{"data":[{"id":1}]}'));response.__exit__=Mock(return_value=False)
        opener=Mock();opener.open.return_value=response
        client=CurseForgeCatalog("unit-test-value",opener=opener)
        self.assertNotIn("unit-test-value",repr(client))
        for _ in range(2):self.assertEqual(client.search("exploration",minecraft_version="1.20.1",loader="forge"),[{"id":1}])
        self.assertEqual(opener.open.call_count,1)
        request=opener.open.call_args.args[0]
        self.assertTrue(request.full_url.startswith("https://api.curseforge.com/v1/mods/search?"))
        self.assertIn("gameVersion=1.20.1",request.full_url)
        self.assertIn("modLoaderType=1",request.full_url)
        self.assertNotIn("unit-test-value",request.full_url)

    def test_file_ids_are_validated(self):
        opener=Mock();client=CurseForgeCatalog("unit-test-value",opener=opener)
        with self.assertRaises(ValueError):client.file(-1,0)
        opener.open.assert_not_called()


if __name__=="__main__":unittest.main()
