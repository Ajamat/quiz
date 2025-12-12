<template>
	<div class="min-h-screen bg-gray-100 p-6">
		<div class="max-w-6xl mx-auto bg-white rounded-xl shadow-lg p-6">
			<!-- Title -->
			<div class="text-center mb-6">
				<h1 class="text-3xl font-bold text-gray-800 mb-2">Web Development Quiz</h1>
				<!-- <h2 class="text-2xl font-semibold text-gray-600">वेब डेवलपमेंट प्रतियोगिता</h2> -->
				<p class="text-gray-500 mt-2">
					HTML, CSS, JavaScript & More | {{ TOTAL }} Questions
				</p>
				<div v-if="isLoading" class="mt-2">
					<span class="text-blue-600 text-sm">⏳ Loading questions...</span>
				</div>
			</div>

			<!-- Header -->
			<header class="flex flex-col md:flex-row justify-between gap-4 mb-4">
				<div class="flex flex-col md:flex-row flex-1 gap-3">
					<input
						v-model="user.name"
						type="text"
						placeholder="Full name "
						class="px-3 py-2 border rounded-lg"
						:disabled="started"
					/>
					<input
						v-model="user.email"
						type="email"
						placeholder="Email address "
						class="px-3 py-2 border rounded-lg"
						:disabled="started"
					/>
				</div>

				<div class="text-right text-sm">
					<div>
						Time left :
						<span class="font-bold text-red-600">{{ formatTime }}</span>
					</div>
					<div class="text-gray-500">Status : {{ status }}</div>
				</div>

				<div class="flex flex-col gap-2">
					<button
						v-if="!started"
						@click="startQuiz"
						class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
					>
						Start Quiz
					</button>
					<button
						v-else
						@click="finishQuiz"
						class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
					>
						Submit
					</button>
				</div>
			</header>

			<!-- Main Content -->
			<div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
				<!-- Question Panel -->
				<div class="lg:col-span-2 bg-gray-50 rounded-xl p-6">
					<!-- Loading State -->
					<div v-if="isLoading" class="text-center py-8">
						<div
							class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"
						></div>
						<p class="text-gray-600">Loading questions...</p>
					</div>

					<!-- No Questions State -->
					<div v-else-if="questions.length === 0" class="text-center py-8">
						<p class="text-gray-600 mb-4">No questions available</p>
						<button
							@click="loadDefaultQuestions()"
							class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
						>
							Load Sample Questions
						</button>
					</div>

					<!-- Questions Display -->
					<div v-else-if="!finished">
						<div class="flex justify-between items-center mb-2">
							<h3 class="font-semibold">
								Question {{ current + 1 }} of {{ TOTAL }} / प्रश्न
								{{ current + 1 }} में से {{ TOTAL }}
							</h3>
							<span class="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded">
								{{ currentCategory }}
							</span>
						</div>

						<!-- Quiz Not Started Warning -->
						<div
							v-if="!started"
							class="mb-4 p-4 bg-amber-50 border border-amber-200 rounded-lg"
						>
							<div class="flex items-center gap-2">
								<span class="text-amber-600">⚠️</span>
								<p class="text-amber-800 font-medium">
									Please enter your name and email, then click "Start Quiz" to
									begin answering questions.
								</p>
							</div>
							<p class="text-amber-700 text-sm mt-1">
								कृपया अपना नाम और ईमेल दर्ज करें, फिर प्रश्नों के उत्तर देने के लिए
								"प्रारंभ करें" पर क्लिक करें।
							</p>
						</div>

						<!-- English Question -->
						<div class="mb-4">
							<p class="text-lg font-medium text-gray-800 mb-2">
								{{ questions[current].text }}
							</p>
							<!-- Hindi Question -->
							<p class="text-base text-gray-600 italic">
								{{ questions[current].text_hi }}
							</p>
						</div>

						<div class="flex flex-col gap-3">
							<label
								v-for="(choice, idx) in questions[current].choices"
								:key="idx"
								class="flex items-center gap-3 border rounded-lg px-4 py-3 transition-colors"
								:class="{
									'bg-blue-100 border-blue-300':
										answers[current] === idx && started,
									'cursor-pointer hover:bg-blue-50': started,
									'cursor-not-allowed opacity-50 bg-gray-50': !started,
								}"
							>
								<input
									type="radio"
									:name="'q' + current"
									:value="idx"
									v-model="answers[current]"
									@change="updateJumpButton(current)"
									:disabled="!started"
									class="w-4 h-4"
									:class="{
										'cursor-not-allowed': !started,
									}"
								/>
								<span class="text-base" :class="{ 'text-gray-400': !started }">{{
									choice
								}}</span>
							</label>
						</div>

						<div class="flex items-center gap-3 mt-6">
							<button
								@click="prevQuestion"
								:disabled="!started || current === 0"
								class="px-4 py-2 rounded-lg border hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
							>
								Previous
							</button>
							<button
								@click="nextQuestion"
								:disabled="!started || current === TOTAL - 1"
								class="px-4 py-2 rounded-lg border hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
							>
								Next
							</button>
							<div class="flex-1"></div>
							<button
								@click="toggleMark"
								:disabled="!started"
								class="px-3 py-2 rounded-lg border hover:bg-yellow-50 disabled:opacity-50 disabled:cursor-not-allowed"
								:class="{
									'bg-yellow-100 border-yellow-400': marked[current] && started,
								}"
							>
								{{ marked[current] ? "Unmark " : "Mark " }}
							</button>
							<button
								@click="clearAnswer"
								:disabled="!started"
								class="px-3 py-2 rounded-lg border hover:bg-red-50 disabled:opacity-50 disabled:cursor-not-allowed"
							>
								Clear
							</button>
							<button
								@click="finishQuiz"
								:disabled="!started"
								class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed disabled:bg-gray-400"
							>
								Submit
							</button>
						</div>
					</div>

					<!-- Results -->
					<div v-else>
						<h3 class="font-bold mb-4 text-xl">Results</h3>
						<div class="bg-blue-50 p-4 rounded-lg mb-4">
							<p class="space-y-2">
								<span class="block"
									><strong>Name / नाम:</strong> {{ user.name }}</span
								>
								<span class="block"
									><strong>Email / ईमेल:</strong> {{ user.email }}</span
								>
								<span class="block text-lg"
									><strong>Score / स्कोर:</strong> {{ score }} / {{ TOTAL }} ({{
										percent
									}}%)</span
								>
							</p>
						</div>
						<div class="mt-3 flex gap-3">
							<button
								@click="downloadPdf"
								class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
							>
								📄 Download PDF
							</button>
							<button
								@click="showDetails = !showDetails"
								class="px-4 py-2 border rounded-lg hover:bg-gray-50"
							>
								{{ showDetails ? "Hide Details" : "Show Details" }}
							</button>
						</div>

						<pre
							v-if="showDetails"
							class="mt-4 text-sm bg-gray-100 p-4 rounded-lg whitespace-pre-wrap max-h-96 overflow-y-auto"
							>{{ details }}
            </pre
						>
					</div>
				</div>

				<!-- Jump Grid -->
				<aside class="bg-gray-50 rounded-xl p-6">
					<h4 class="font-semibold mb-3">Questions / प्रश्न</h4>

					<!-- Category Labels -->
					<div class="mb-4 space-y-2 text-xs">
						<div class="flex items-center gap-2">
							<div class="w-3 h-3 bg-red-100 border border-red-300 rounded"></div>
							<span>HTML (1-10)</span>
						</div>
						<div class="flex items-center gap-2">
							<div class="w-3 h-3 bg-blue-100 border border-blue-300 rounded"></div>
							<span>CSS (11-20)</span>
						</div>
						<div class="flex items-center gap-2">
							<div
								class="w-3 h-3 bg-purple-100 border border-purple-300 rounded"
							></div>
							<span>JavaScript (21-30)</span>
						</div>
						<div class="flex items-center gap-2">
							<div class="w-3 h-3 bg-gray-200 border border-gray-300 rounded"></div>
							<span>Mixed (31-50)</span>
						</div>
					</div>

					<div class="grid grid-cols-5 gap-1">
						<button
							v-for="(q, i) in questions"
							:key="i"
							:disabled="!started"
							class="h-8 w-8 rounded-md border text-xs font-medium"
							:class="{
								'bg-blue-600 text-white': current === i && started,
								'bg-green-200 border-green-400':
									answers[i] !== null && current !== i && started,
								'border-yellow-500 border-2 bg-yellow-100':
									marked[i] && current !== i && started,
								'hover:bg-gray-200': current !== i && started,
								'bg-red-50 border-red-200':
									i < 10 &&
									current !== i &&
									answers[i] === null &&
									!marked[i] &&
									started,
								'bg-blue-50 border-blue-200':
									i >= 10 &&
									i < 20 &&
									current !== i &&
									answers[i] === null &&
									!marked[i] &&
									started,
								'bg-purple-50 border-purple-200':
									i >= 20 &&
									i < 30 &&
									current !== i &&
									answers[i] === null &&
									!marked[i] &&
									started,
								'bg-gray-100 border-gray-200':
									i >= 30 &&
									current !== i &&
									answers[i] === null &&
									!marked[i] &&
									started,
								'opacity-50 cursor-not-allowed bg-gray-100': !started,
							}"
							@click="started ? goToQuestion(i) : null"
						>
							{{ i + 1 }}
						</button>
					</div>

					<!-- Legend -->
					<div class="mt-4 text-xs space-y-1">
						<div class="flex items-center gap-2">
							<div class="w-4 h-4 bg-blue-600 rounded"></div>
							<span>Current</span>
						</div>
						<div class="flex items-center gap-2">
							<div
								class="w-4 h-4 bg-green-200 border border-green-400 rounded"
							></div>
							<span>Answered</span>
						</div>
						<div class="flex items-center gap-2">
							<div
								class="w-4 h-4 bg-yellow-100 border-2 border-yellow-500 rounded"
							></div>
							<span>Marked</span>
						</div>
					</div>
				</aside>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, reactive, computed, onBeforeUnmount, onMounted } from "vue";
import { jsPDF } from "jspdf";

// Dynamic questions data - will be loaded from API or props
const questionsData = ref([]);
const TOTAL = computed(() => questionsData.value.length);

// User info
const user = reactive({ name: "", email: "" });

// Quiz state
const started = ref(false);
const finished = ref(false);
const current = ref(0);
const timeLeft = ref(30 * 60); // 30 minutes
const language = ref("en"); // 'en' for English, 'hi' for Hindi
let timer = null;

// Data
const questions = ref([]);
const answers = ref([]);
const marked = ref([]);
const showDetails = ref(false);
const isLoading = ref(false);

// Function to load questions dynamically
const loadQuestions = async (questionSet) => {
	isLoading.value = true;
	try {
		// If questionSet is provided, use it directly
		if (Array.isArray(questionSet) && questionSet.length > 0) {
			questionsData.value = questionSet;
			initializeQuiz();
		} else {
			// Load from API
			await loadQuestionsFromAPI();
		}
	} catch (error) {
		console.error("Error loading questions:", error);
		await loadDefaultQuestions();
	} finally {
		isLoading.value = false;
	}
};

// Load questions from API
const loadQuestionsFromAPI = async () => {
	try {
		const res = await fetch("http://qu.localhost:8080/api/method/quiz.api.get_quiz_questions");
		const data = await res.json();

		if (data.message && Array.isArray(data.message)) {
			questionsData.value = data.message;
			initializeQuiz();
			console.log("Questions loaded from API:", questionsData.value);
		} else {
			throw new Error("Invalid API response format");
		}
	} catch (error) {
		console.error("Failed to load questions from API:", error);
		throw error;
	}
};

// Load default sample questions
const loadDefaultQuestions = async () => {
	questionsData.value = [];
	initializeQuiz();
	console.log("Default questions loaded:", questionsData.value);
};

// Initialize quiz with loaded questions
const initializeQuiz = () => {
	questions.value = [];
	questionsData.value.forEach((item, index) => {
		questions.value.push({
			text: `Q${index + 1}: ${item.question}`,
			text_hi: `प्र${index + 1}: ${item.question_hindi || item.question}`,
			choices: item.options,
			correctIndex: item.correctIndex,
		});
	});

	// Initialize arrays based on question count
	answers.value = Array(TOTAL.value).fill(null);
	marked.value = Array(TOTAL.value).fill(false);
};

// Computed
const formatTime = computed(() => {
	const mm = String(Math.floor(timeLeft.value / 60)).padStart(2, "0");
	const ss = String(timeLeft.value % 60).padStart(2, "0");
	return `${mm}:${ss}`;
});

const currentCategory = computed(() => {
	const index = current.value;
	const question = questionsData.value[index];
	if (question && question.category) {
		return question.category;
	}
	// Default category detection based on question content or index
	const totalQuestions = TOTAL.value;
	const questionsPerCategory = Math.ceil(totalQuestions / 4);

	if (index < questionsPerCategory) return "HTML";
	if (index < questionsPerCategory * 2) return "CSS";
	if (index < questionsPerCategory * 3) return "JavaScript";
	return "Mixed Topics";
});

const status = computed(() => {
	if (!started.value) return "Not started / शुरू नहीं हुआ";
	if (finished.value) return "Completed / पूर्ण";
	return "In progress / प्रगति में";
});
const score = computed(() =>
	answers.value.reduce(
		(acc, ans, i) => (ans !== null && ans === questions.value[i].correctIndex ? acc + 1 : acc),
		0,
	),
);

const percent = computed(() => Math.round((score.value / TOTAL.value) * 100));

const details = computed(() =>
	questions.value
		.map((q, i) => {
			const selected = answers.value[i] === null ? "No answer" : q.choices[answers.value[i]];
			const correct = q.choices[q.correctIndex];
			const ok = answers.value[i] === q.correctIndex ? "✓" : "✗";
			return `${i + 1}. Selected: ${selected} | Correct: ${correct} | ${ok}`;
		})
		.join("\n"),
);

// Methods
function startQuiz() {
	if (!user.name || !user.email) {
		alert("Please enter name & email / कृपया नाम और ईमेल दर्ज करें");
		return;
	}
	started.value = true;
	timer = setInterval(() => {
		if (timeLeft.value > 0) timeLeft.value--;
		else finishQuiz();
	}, 1000);
}

function prevQuestion() {
	if (current.value > 0) current.value--;
}

function nextQuestion() {
	if (current.value < TOTAL.value - 1) current.value++;
}

function goToQuestion(i) {
	current.value = i;
}

function toggleMark() {
	marked.value[current.value] = !marked.value[current.value];
}

function clearAnswer() {
	answers.value[current.value] = null;
}

function updateJumpButton(i) {
	// Just triggers reactivity for answered highlighting
	answers.value = [...answers.value];
}

function toggleLanguage() {
	language.value = language.value === "en" ? "hi" : "en";
}

// Expose methods for external use
const setQuestions = (newQuestions) => {
	loadQuestions(newQuestions);
};

// For debugging - expose to window in development
if (import.meta.env.DEV) {
	window.quizApp = {
		setQuestions,
		loadDefaultQuestions,
		questionsData: questionsData.value,
		questions: questions.value,
	};
}

function finishQuiz() {
	clearInterval(timer);
	finished.value = true;
}

function downloadPdf() {
	const doc = new jsPDF({ unit: "pt", format: "a4" });
	let y = 40;

	// Header
	doc.setFontSize(18);
	doc.setFont(undefined, "bold");
	doc.text("Quiz Assessment Report", 40, y);
	y += 25;

	doc.setFontSize(12);
	doc.setFont(undefined, "normal");
	doc.text("50 Question HTML/CSS/JavaScript Knowledge Assessment", 40, y);
	y += 30;

	// Student Information Section
	doc.setFontSize(14);
	doc.setFont(undefined, "bold");
	doc.text("Student Information", 40, y);
	y += 20;

	doc.setFontSize(11);
	doc.setFont(undefined, "normal");
	doc.text(`Name: ${user.name}`, 40, y);
	y += 15;
	doc.text(`Email: ${user.email}`, 40, y);
	y += 15;
	doc.text(`Student ID: ${Math.floor(Math.random() * 1000) + 1}`, 40, y);
	y += 15;

	const now = new Date();
	doc.text(`Quiz Date: ${now.toLocaleDateString()}`, 40, y);
	y += 15;
	doc.text(`Quiz Time: ${now.toLocaleTimeString()}`, 40, y);
	y += 30;

	// Quiz Results Summary
	doc.setFontSize(14);
	doc.setFont(undefined, "bold");
	doc.text("Quiz Results Summary", 40, y);
	y += 20;

	doc.setFontSize(11);
	doc.setFont(undefined, "normal");
	doc.text(`Final Score: ${percent.value}%`, 40, y);
	y += 15;
	doc.text(`Correct Answers: ${score.value}/50`, 40, y);
	y += 15;
	doc.text(`Wrong Answers: ${TOTAL.value - score.value}/50`, 40, y);
	y += 15;

	// Status with color coding
	const status = percent.value >= 60 ? "Congratulations! You Passed!" : "Better luck next time!";
	if (percent.value >= 60) {
		doc.setTextColor(0, 128, 0); // Green
	} else {
		doc.setTextColor(255, 0, 0); // Red
	}
	doc.setFont(undefined, "bold");
	doc.text(`Status: ${status}`, 40, y);
	doc.setTextColor(0, 0, 0); // Reset to black
	doc.setFont(undefined, "normal");
	y += 40;

	// Detailed Question Responses
	doc.setFontSize(14);
	doc.setFont(undefined, "bold");
	doc.text("Detailed Question Responses", 40, y);
	y += 25;

	doc.setFontSize(10);
	doc.setFont(undefined, "normal");

	for (let i = 0; i < questions.value.length; i++) {
		const q = questions.value[i];
		const userAnswer = answers.value[i];
		const isCorrect = userAnswer === q.correctIndex;

		// Check if we need a new page
		if (y > 700) {
			doc.addPage();
			y = 40;
		}

		// Question title
		doc.setFont(undefined, "bold");
		const questionText = `Q${i + 1}. ${questionsData.value[i].question}`;
		const questionLines = doc.splitTextToSize(questionText, 500);
		doc.text(questionLines, 40, y);
		y += questionLines.length * 12;

		// Options
		doc.setFont(undefined, "normal");
		for (let j = 0; j < q.choices.length; j++) {
			const optionLetter = String.fromCharCode(65 + j); // A, B, C, D
			let optionText = `${optionLetter}. ${q.choices[j]}`;

			// Mark correct answer in green
			if (j === q.correctIndex) {
				doc.setTextColor(0, 128, 0);
				optionText += " ✓ CORRECT ANSWER";
			}

			// Mark user's wrong answer in red
			if (userAnswer === j && !isCorrect) {
				doc.setTextColor(255, 0, 0);
				optionText += " ✗ WRONG (Your Answer)";
			}

			// Mark user's correct answer
			if (userAnswer === j && isCorrect) {
				doc.setTextColor(0, 128, 0);
				optionText += " ✓ CORRECT (Your Answer)";
			}

			const optionLines = doc.splitTextToSize(optionText, 450);
			doc.text(optionLines, 55, y);
			y += optionLines.length * 12;

			doc.setTextColor(0, 0, 0); // Reset color
		}

		// Show if no answer was selected
		if (userAnswer === null) {
			doc.setTextColor(255, 0, 0);
			doc.text("No answer selected", 55, y);
			y += 12;
			doc.setTextColor(0, 0, 0);
		}

		y += 15; // Space between questions
	}

	// Save the PDF
	const timestamp = new Date().toISOString().slice(0, 10);
	doc.save(`Quiz_Report_${user.name.replace(/\s+/g, "_") || "Student"}_${timestamp}.pdf`);
}

// For debugging - expose to window in development
if (import.meta.env.DEV) {
	window.quizApp = {
		setQuestions,
		loadDefaultQuestions,
		loadQuestionsFromAPI,
		questionsData,
		questions,
		reloadQuestions: () => loadQuestions(),
	};
}

// Load questions when component mounts
onMounted(() => {
	loadQuestions();
});

onBeforeUnmount(() => clearInterval(timer));
</script>
