"""Console output for key check results."""


def print_result(name, masked_key, endpoint, deployment, passed, reason):
    """Print one key's result block."""
    print(f"{name}")
    print(f"  Key:        {masked_key}")
    print(f"  Endpoint:   {endpoint}")
    print(f"  Deployment: {deployment}")
    print(f"  Result:     {'PASS' if passed else 'FAIL'}")
    if not passed:
        print(f"  Reason:     {reason}")
    print()
