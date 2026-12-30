from support import ROOT, one, snapshot
from importer import load


def verify_import(admin, importer, directory):
    counts, history = snapshot(admin)
    original_identity = one(admin, "SELECT md5(string_agg(observation_id::text, ',' ORDER BY observation_id)) FROM monitor.observation")
    repeated = load(importer, ROOT / "wfp_markets_eth.csv", ROOT / "wfp_food_prices_eth.csv")
    assert (repeated["markets_loaded"], repeated["observations_loaded"], repeated["rejected"],
            repeated["unchanged"]) == (0, 0, 0, 66452)
    assert snapshot(admin)[1] == history
    assert one(admin, "SELECT md5(string_agg(observation_id::text, ',' ORDER BY observation_id)) FROM monitor.observation") == original_identity
    assert one(admin, "SELECT count(*) FROM monitor.observation") == counts["observation"]
    header, valid, *_ = (ROOT / "wfp_food_prices_eth.csv").read_text().splitlines()
    invalid = valid.rsplit(",", 2)[0] + ",-42,10"
    sample = directory / "verification_prices.csv"
    sample.write_text("\n".join((header, valid, valid, invalid)) + "\n")
    dirty = load(importer, ROOT / "wfp_markets_eth.csv", sample)
    assert dirty["observations_loaded"] == 0 and dirty["rejected"] == 2
    assert [r["line"] for r in dirty["rejection_details"]] == [3, 4]
    for detail in dirty["rejection_details"]:
        print(f"Rejected {detail['filename']} line {detail['line']}: {detail['reason']}")
    print("Reimport: 66,452 source rows unchanged; zero new observations; case history and observation identity preserved.")
