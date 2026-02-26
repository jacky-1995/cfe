from ftplib import FTP
import os
import logging

BUF_SIZE = 1024


def parasing_url(url: str):
    # ftp://host[:port]/path
    # remove prefix
    url = url[6:]
    items = url.split(':')
    # have port
    if len(items) > 1:
        host = items[0]
        items = items[1].split('/')
        port = items[0]
    else:
        port = 21
        items = items[0].split('/')
        host = items[0]
    path = '/' + '/'.join(items[1:])
    if not path.endswith('/'):
        path += '/'
    return (host, port, path)


def upload_file(local, url, encoding='utf-8', user='anonymous', passwd='', connect_timeout_s=10):
    ftp = FTP()
    try:
        ftp.encoding = encoding
        ftp.set_debuglevel(2)
        host, port, path = parasing_url(url)
        ftp.connect(host, port, timeout=connect_timeout_s)
        ftp.login(user, passwd)
        ftp.set_pasv(False)
        with open(local, 'rb') as f:
            ftp.storbinary('STOR ' + path +
                           os.path.basename(local), f, BUF_SIZE)
            ftp.set_debuglevel(0)
        return True
    except Exception as e:
        logging.error(e)
    finally:
        try:
            ftp.quit()
        except:
            pass
    return False


def download_file(local, url, encoding='utf-8', user='anonymous', passwd='', connect_timeout_s=10):
    ftp = FTP()
    try:
        ftp.encoding = encoding
        ftp.set_debuglevel(2)
        host, port, path = parasing_url(url)
        ftp.connect(host, port, timeout=connect_timeout_s)
        ftp.login(user, passwd)
        ftp.set_pasv(False)
        with open(local, 'wb') as f:
            ftp.retrbinary('RETR ' + path +
                           os.path.basename(local), f.write, BUF_SIZE)
        return True
    except Exception as e:
        logging.error(e)
    finally:
        try:
            ftp.quit()
        except:
            pass
    return False


if __name__ == '__main__':
    url = "ftp://192.168.9.222/test/"
    print(parasing_url(url))
    print("********",upload_file('./settings.json', url))
    print("********",download_file('./settings.json', url))
