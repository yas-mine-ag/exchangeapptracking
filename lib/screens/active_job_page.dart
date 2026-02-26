import 'package:flutter/material.dart';
import '../main.dart'; // AppColors

// ── Job model (shared, put in models/ if preferred) ───────────────────────────
class Job {
  final String containerCode;
  final String from;
  final String to;
  final String driver;
  final JobStatus status;

  const Job({
    required this.containerCode,
    required this.from,
    required this.to,
    required this.driver,
    required this.status,
  });
}

enum JobStatus { active, completed, refused }

// ── Active Job Page ───────────────────────────────────────────────────────────
class ActiveJobPage extends StatelessWidget {
  const ActiveJobPage({super.key});

  final List<Job> _activeJobs = const [
    Job(
      containerCode: 'MSCU 123456 7',
      from: 'Port of Algeirs',
      to: 'Blida',
      driver: 'Ahmed BASSEM',
      status: JobStatus.active,
    ),
    Job(
      containerCode: 'TGHU 765432 1',
      from: 'Port of Algeirs',
      to: 'Blida',
      driver: 'Ahmed BASSEM',
      status: JobStatus.active,
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset('assets/port.jpg', fit: BoxFit.cover),
          Container(color: Colors.black.withOpacity(0.35)),
          SafeArea(
            child: Column(
              children: [
                _buildAppBar(context),
                const SizedBox(height: 8),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                    child: Container(
                      decoration: BoxDecoration(
                        color: Colors.white.withOpacity(0.92),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Column(
                        children: [
                          // ── Tab header ──────────────────────────────
                          _buildTabHeader(context),
                          const Divider(height: 1, color: AppColors.inputBorder),
                          // ── Job list ────────────────────────────────
                          Expanded(child: _buildJobList(_activeJobs)),
                        ],
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
      bottomNavigationBar: _buildBottomNav(context),
    );
  }

  Widget _buildAppBar(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: Row(
        children: [
          IconButton(
            icon: const Icon(Icons.arrow_back, color: AppColors.white),
            onPressed: () => Navigator.pop(context),
          ),
          const Expanded(
            child: Text(
              'My Jobs',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: AppColors.white,
                fontSize: 20,
                fontWeight: FontWeight.w800,
              ),
            ),
          ),
          const SizedBox(width: 48),
        ],
      ),
    );
  }

  Widget _buildTabHeader(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 0),
      child: Row(
        children: [
          // Active tab (selected)
          Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text(
                'Active Job',
                style: TextStyle(
                  fontSize: 15,
                  fontWeight: FontWeight.w700,
                  color: AppColors.orange,
                ),
              ),
              const SizedBox(height: 6),
              Container(
                height: 2.5,
                width: 72,
                decoration: BoxDecoration(
                  color: AppColors.orange,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ],
          ),
          const SizedBox(width: 24),
          // History tab (inactive → navigate)
          GestureDetector(
            onTap: () => Navigator.pushReplacementNamed(context, '/jobs-history'),
            child: const Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  'Jobs History',
                  style: TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                    color: AppColors.greyText,
                  ),
                ),
                SizedBox(height: 6),
                SizedBox(height: 2.5),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildJobList(List<Job> jobs) {
    if (jobs.isEmpty) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.inbox_outlined,
                size: 52, color: AppColors.greyText.withOpacity(0.5)),
            const SizedBox(height: 12),
            const Text('No active jobs',
                style: TextStyle(color: AppColors.greyText, fontSize: 15)),
          ],
        ),
      );
    }

    return ListView.separated(
      padding: const EdgeInsets.all(14),
      itemCount: jobs.length,
      separatorBuilder: (_, __) => const SizedBox(height: 10),
      itemBuilder: (_, i) => _buildJobCard(jobs[i]),
    );
  }

  Widget _buildJobCard(Job job) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(14),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.06),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                job.containerCode,
                style: const TextStyle(
                  fontSize: 15,
                  fontWeight: FontWeight.w800,
                  color: AppColors.darkText,
                ),
              ),
              _buildStatusBadge(job.status),
            ],
          ),
          const SizedBox(height: 10),
          Row(children: [
            const Text('From:  ',
                style: TextStyle(fontSize: 13, color: AppColors.greyText)),
            Text(job.from,
                style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                    color: AppColors.darkText)),
          ]),
          const SizedBox(height: 4),
          Row(children: [
            const Text('To: ',
                style: TextStyle(fontSize: 13, color: AppColors.greyText)),
            Text(job.to,
                style: const TextStyle(
                    fontSize: 13,
                    fontStyle: FontStyle.italic,
                    fontWeight: FontWeight.w600,
                    color: AppColors.darkText)),
          ]),
          const SizedBox(height: 10),
          const Divider(height: 1, color: AppColors.inputBorder),
          const SizedBox(height: 10),
          Row(children: [
            const Icon(Icons.person_outline,
                size: 16, color: AppColors.greyText),
            const SizedBox(width: 6),
            const Text('Driver:  ',
                style: TextStyle(
                    fontSize: 13,
                    color: AppColors.greyText,
                    fontStyle: FontStyle.italic)),
            Text(job.driver,
                style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                    color: AppColors.darkText)),
          ]),
        ],
      ),
    );
  }

  Widget _buildStatusBadge(JobStatus status) {
    Color bg;
    String label;
    switch (status) {
      case JobStatus.active:
        bg = AppColors.orange;
        label = 'Active';
        break;
      case JobStatus.completed:
        bg = AppColors.success;
        label = 'completed';
        break;
      case JobStatus.refused:
        bg = Colors.redAccent;
        label = 'Refused';
        break;
    }
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
      decoration: BoxDecoration(
          color: bg, borderRadius: BorderRadius.circular(20)),
      child: Text(label,
          style: const TextStyle(
              color: Colors.white,
              fontSize: 12,
              fontWeight: FontWeight.w600)),
    );
  }

  Widget _buildBottomNav(BuildContext context) {
    return Container(
      height: 70,
      decoration: const BoxDecoration(
        color: AppColors.white,
        boxShadow: [
          BoxShadow(
              color: Colors.black12,
              blurRadius: 10,
              offset: Offset(0, -2))
        ],
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _navItem(Icons.home_outlined, 'Home',
              onTap: () =>
                  Navigator.pushReplacementNamed(context, '/home')),
          _navItem(Icons.location_on_outlined, '',
              onTap: () {}),
          GestureDetector(
            onTap: () => Navigator.pushNamed(context, '/createjob'),
            child: Container(
              width: 52,
              height: 52,
              decoration: BoxDecoration(
                color: AppColors.orange,
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                      color: AppColors.orange.withOpacity(0.4),
                      blurRadius: 12,
                      offset: const Offset(0, 4))
                ],
              ),
              child:
              const Icon(Icons.add, color: Colors.white, size: 28),
            ),
          ),
          _navItem(Icons.local_shipping_outlined, '', onTap: () {}),
          _navItem(Icons.person_outline, '',
              onTap: () =>
                  Navigator.pushNamed(context, '/profile')),
        ],
      ),
    );
  }

  Widget _navItem(IconData icon, String label,
      {required VoidCallback onTap}) {
    return GestureDetector(
      onTap: onTap,
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(icon, color: AppColors.navy, size: 24),
          if (label.isNotEmpty)
            Text(label,
                style: const TextStyle(
                    fontSize: 10,
                    color: AppColors.navy,
                    fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }
}