def test_imports():
    import factorisation
    from factorisation import number_theory, utils, plotting
    assert hasattr(number_theory, 'is_prime') or hasattr(number_theory, 'tonelli_shanks')
    assert hasattr(utils, 'generate_dataset')
    assert hasattr(plotting, 'plot')
