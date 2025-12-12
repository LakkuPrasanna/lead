class CrossOriginOpenerPolicyMiddleware:
    def _init_(self, get_response):
        self.get_response = get_response

    def _call_(self, request):
        # Get the response
        response = self.get_response(request)

        # Add the required headers to every response
        response['Cross-Origin-Opener-Policy'] = 'same-origin-allow-popups'  # or modify it as per your needs
        response['Cross-Origin-Resource-Policy'] = 'cross-origin'
        response['Access-Control-Allow-Origin'] = '*'  # or specify a specific origin

        return response