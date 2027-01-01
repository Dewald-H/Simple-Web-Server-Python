import os

from server_exception import ServerException


class base_case:
    '''Parent for case handlers.'''

    def handle_file(self, handler, full_path):
        try:
            with open(full_path, 'rb') as reader:
                content = reader.read()
            handler.send_content(content)
        except IOError as msg:
            msg = "'{0}' cannot be read: {1}".format(full_path, msg)
            handler.handle_error(msg)

    def index_path(self, handler):
        return os.path.join(handler.full_path, 'index.html')

    def test(self, handler):
        raise NotImplementedError('Not implemented.')

    def act(self, handler):
        raise NotImplementedError('Not implemented.')


class case_no_file(base_case):
    '''File or directory does not exist.'''

    def test(self, handler):
        return not os.path.exists(handler.full_path)

    def act(self, handler):
        raise ServerException("'{0}' not found".format(handler.path))


class case_cgi_file(base_case):
    '''Something runnable.'''

    def test(self, handler):
        return (
            os.path.isfile(handler.full_path)
            and handler.full_path.endswith('.py')
        )

    def act(self, handler):
        handler.run_cgi(handler.full_path)


class case_existing_file(base_case):
    '''File exists.'''

    def test(self, handler):
        return os.path.isfile(handler.full_path)

    def act(self, handler):
        self.handle_file(handler, handler.full_path)


class case_directory_index_file(base_case):
    '''Serve index.html page for a directory.'''

    def test(self, handler):
        return (
            os.path.isdir(handler.full_path)
            and os.path.isfile(self.index_path(handler))
        )

    def act(self, handler):
        self.handle_file(handler, self.index_path(handler))


class case_directory_no_index_file(base_case):
    '''Serve listing for a directory without an index.html page.'''

    def test(self, handler):
        return (
            os.path.isdir(handler.full_path)
            and not os.path.isfile(self.index_path(handler))
        )

    def act(self, handler):
        handler.list_dir(handler.full_path)


class case_always_fail(base_case):
    '''Base case if nothing else worked.'''

    def test(self, handler):
        return True

    def act(self, handler):
        raise ServerException("Unknown object '{0}'".format(handler.path))
