import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';

import '../../../core/ui/app_button.dart';
import '../../../core/ui/app_text_field.dart';
import '../../../config/const/app_colors.dart';
import '../providers/auth_provider.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _email = TextEditingController();
  final _name = TextEditingController();
  final _password = TextEditingController();
  final _confirm = TextEditingController();

  @override
  void dispose() {
    _email.dispose();
    _name.dispose();
    _password.dispose();
    _confirm.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    return Scaffold(
      appBar: AppBar(title: const Text('Create account')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              AppTextField(controller: _name, label: 'Full name'),
              const SizedBox(height: 12),
              AppTextField(
                controller: _email,
                label: 'Email',
                keyboardType: TextInputType.emailAddress,
              ),
              const SizedBox(height: 12),
              AppTextField(
                controller: _password,
                label: 'Password',
                obscureText: true,
              ),
              const SizedBox(height: 12),
              AppTextField(
                controller: _confirm,
                label: 'Confirm password',
                obscureText: true,
              ),
              if (auth.error != null) ...[
                const SizedBox(height: 12),
                Text(auth.error!, style: const TextStyle(color: AppColors.error)),
              ],
              const SizedBox(height: 20),
              AppButton(
                label: 'Create account',
                loading: auth.isLoading,
                onPressed: () async {
                  if (_name.text.trim().isEmpty ||
                      !_email.text.contains('@') ||
                      _password.text.isEmpty ||
                      _password.text != _confirm.text) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('Check name, email and matching passwords.'),
                      ),
                    );
                    return;
                  }
                  await context.read<AuthProvider>().register(
                        email: _email.text.trim(),
                        fullName: _name.text.trim(),
                        password: _password.text,
                        passwordConfirm: _confirm.text,
                      );
                },
              ),
              TextButton(
                onPressed: () => context.go('/login'),
                child: const Text('Already have an account? Sign in'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
