from processor.processorfactory import get_processor


def test_poll_once():
    proc = get_processor()
    assert proc is not None
    res = proc.poll_once()
    print('processor poll_once ->', res)
    proc.close()


if __name__ == '__main__':
    test_poll_once()
